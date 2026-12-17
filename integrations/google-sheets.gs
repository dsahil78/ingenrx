const sheetName = 'Inquiries';
const recipient = 'contact@ingenrx.com';
const originalHeaders = ['Submission ID', 'Received at', 'Name', 'Email', 'Organization', 'Message', 'Email status'];
const contextColumns = {
  country: 'Country', region: 'Region', device: 'Device', browser: 'Browser',
  operatingSystem: 'Operating system', referrer: 'Referrer', utmSource: 'UTM source',
  utmMedium: 'UTM medium', utmCampaign: 'UTM campaign',
};
const headers = [...originalHeaders, ...Object.values(contextColumns)];

// Run from the Apps Script editor attached to the private spreadsheet.
function setup() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = book.getSheetByName(sheetName) || book.insertSheet(sheetName);
  const missingColumns = headers.length - sheet.getMaxColumns();
  if (missingColumns > 0) sheet.insertColumnsAfter(sheet.getMaxColumns(), missingColumns);
  const header = sheet.getRange(1, 1, 1, headers.length);
  if (sheet.getLastRow()) {
    const existing = header.getValues()[0];
    if (originalHeaders.some((name, index) => existing[index] !== name)
        || headers.some((name, index) => index >= originalHeaders.length && existing[index] && existing[index] !== name)) {
      throw new Error('The Inquiries tab uses different column headings. Preserve the existing columns before running setup.');
    }
  }
  header.setValues([headers]).setFontWeight('bold');
  sheet.setFrozenRows(1);
  sheet.setColumnWidths(1, headers.length, 160);
  sheet.setColumnWidth(6, 440);
  sheet.getRange('F:F').setWrap(true);
  PropertiesService.getScriptProperties().setProperty('INQUIRY_SPREADSHEET_ID', book.getId());
  // Request mail authorization during setup, without sending an email.
  MailApp.getRemainingDailyQuota();
  // Recover pending notifications if the immediate background request fails.
  if (!ScriptApp.getProjectTriggers().some(trigger => trigger.getHandlerFunction() === 'sendPendingInquiries')) {
    ScriptApp.newTrigger('sendPendingInquiries').timeBased().everyMinutes(5).create();
  }
}

function json(result) {
  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}

function literal(value) {
  return /^[=+\-@\t\r\n]/.test(value) ? "'" + value : value;
}

function findInquiry(sheet, id) {
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) return null;
  return sheet.getRange(2, 1, lastRow - 1, 1).createTextFinder(id).matchEntireCell(true).findNext();
}

function notifyInquiry(sheet, id) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return false;
  let details;
  try {
    const existing = findInquiry(sheet, id);
    if (!existing) return false;
    const row = existing.getRow();
    details = sheet.getRange(row, 1, 1, originalHeaders.length).getDisplayValues()[0];
    if (details[6] !== 'Pending') return details[6] === 'Sent' || details[6] === 'Sending';
    // Claim the record before releasing the lock, so other inquiries can be saved during email delivery.
    sheet.getRange(row, 7).setValue('Sending');
    SpreadsheetApp.flush();
  } finally {
    lock.releaseLock();
  }

  let emailStatus = 'Sent';
  try {
    MailApp.sendEmail({
      to: recipient,
      replyTo: details[3],
      name: 'INGENrx Website',
      subject: 'New inquiry from the INGENrx website',
      body: `Name: ${details[2]}\nEmail: ${details[3]}\nOrganization: ${details[4]}\n\n${details[5]}`,
    });
  } catch (_) {
    emailStatus = 'Failed';
  }

  const current = findInquiry(sheet, id);
  if (current) {
    sheet.getRange(current.getRow(), 7).setValue(emailStatus);
    SpreadsheetApp.flush();
  }
  return emailStatus === 'Sent';
}

function sendPendingInquiries() {
  const bookId = PropertiesService.getScriptProperties().getProperty('INQUIRY_SPREADSHEET_ID');
  const sheet = SpreadsheetApp.openById(bookId).getSheetByName(sheetName);
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) return;
  const entries = sheet.getRange(2, 1, lastRow - 1, originalHeaders.length).getValues();
  for (const entry of entries.filter(row => row[6] === 'Pending').slice(0, 10)) {
    notifyInquiry(sheet, entry[0]);
  }
}

function doPost(event) {
  const properties = PropertiesService.getScriptProperties();
  const secret = properties.getProperty('INQUIRY_SHARED_SECRET');
  const bookId = properties.getProperty('INQUIRY_SPREADSHEET_ID');
  let data;
  try {
    data = JSON.parse(event.postData.contents);
  } catch (_) {
    return json({ saved: false });
  }
  if (!secret || !bookId || !data || data.secret !== secret) return json({ saved: false });

  const id = data.submissionId;
  if (typeof id !== 'string' || !/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id)) {
    return json({ saved: false });
  }
  const sheet = SpreadsheetApp.openById(bookId).getSheetByName(sheetName);
  if (data.operation === 'notify') return json({ notified: notifyInquiry(sheet, id) });
  if (data.operation && data.operation !== 'save') return json({ saved: false });

  const limits = { name: 120, email: 254, organization: 160, message: 4000 };
  for (const [key, limit] of Object.entries(limits)) {
    if (typeof data[key] !== 'string' || !data[key].trim() || data[key].length > limit) {
      return json({ saved: false });
    }
  }
  if (!/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(data.email)) return json({ saved: false });

  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return json({ saved: false });
  try {
    const lastRow = sheet.getLastRow();
    const existing = findInquiry(sheet, id);
    if (existing) {
      const pending = sheet.getRange(existing.getRow(), 7).getValue() === 'Pending';
      return json({ saved: true, notificationPending: pending });
    }

    const row = lastRow + 1;
    const context = Object.keys(contextColumns).map(key => {
      const value = data.context?.[key];
      return typeof value === 'string' ? literal(value.slice(0, 250)) : '';
    });
    sheet.getRange(row, 1, 1, headers.length).setValues([[
      id, new Date(), literal(data.name), literal(data.email), literal(data.organization),
      literal(data.message), 'Pending', ...context,
    ]]);
    SpreadsheetApp.flush();

    return json({ saved: true, notificationPending: true });
  } finally {
    lock.releaseLock();
  }
}

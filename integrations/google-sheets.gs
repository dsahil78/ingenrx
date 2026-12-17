const sheetName = 'Inquiries';
const recipient = 'contact@ingenrx.com';
const originalHeaders = ['Submission ID', 'Received at', 'Name', 'Email', 'Organization', 'Message', 'Email status'];
const contextColumns = {
  country: 'Country', region: 'Region', device: 'Device', browser: 'Browser',
  operatingSystem: 'Operating system', referrer: 'Referrer', utmSource: 'UTM source',
  utmMedium: 'UTM medium', utmCampaign: 'UTM campaign',
};
const headers = [...originalHeaders, ...Object.values(contextColumns)];
const sessionSheetName = 'Website sessions';
const sessionHeaders = [
  'Session ID', 'First seen', 'Last seen', 'Visible seconds (estimated)', 'Page views', 'Page journey',
  'Landing page', 'Last page viewed', ...Object.values(contextColumns), 'Update version',
];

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
  const sessions = book.getSheetByName(sessionSheetName) || book.insertSheet(sessionSheetName);
  const missingSessionColumns = sessionHeaders.length - sessions.getMaxColumns();
  if (missingSessionColumns > 0) sessions.insertColumnsAfter(sessions.getMaxColumns(), missingSessionColumns);
  const sessionHeader = sessions.getRange(1, 1, 1, sessionHeaders.length);
  if (sessions.getLastRow() && sessionHeader.getValues()[0].join('|') !== sessionHeaders.join('|')) {
    throw new Error('The Website sessions tab uses different column headings. Preserve the existing columns before running setup.');
  }
  sessionHeader.setValues([sessionHeaders]).setFontWeight('bold');
  sessions.setFrozenRows(1);
  sessions.setColumnWidths(1, sessionHeaders.length, 160);
  sessions.setColumnWidth(6, 380);
  sessions.getRange('F:F').setWrap(true);
  sessions.hideColumns(sessionHeaders.length);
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

function findRecord(sheet, id) {
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) return null;
  return sheet.getRange(2, 1, lastRow - 1, 1).createTextFinder(id).matchEntireCell(true).findNext();
}

function notifyInquiry(sheet, id) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return false;
  let details;
  try {
    const existing = findRecord(sheet, id);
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

  const current = findRecord(sheet, id);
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

function contextValues(context) {
  return Object.keys(contextColumns).map(key => {
    const value = context?.[key];
    return typeof value === 'string' ? literal(value.slice(0, 250)) : '';
  });
}

function saveVisitorSession(book, data) {
  if (typeof data.sessionId !== 'string' || !/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(data.sessionId)
      || !Number.isSafeInteger(data.version) || data.version < 1 || data.version > 10000
      || !Number.isInteger(data.visibleSeconds) || data.visibleSeconds < 0 || data.visibleSeconds > 28800
      || !Array.isArray(data.pages) || data.pages.length < 1 || data.pages.length > 50
      || !data.pages.every(page => typeof page === 'string' && page.length <= 160 && /^\/(?:[a-z0-9-]+\/)*$/.test(page))) {
    return json({ saved: false });
  }
  const sheet = book.getSheetByName(sessionSheetName);
  if (!sheet) return json({ saved: false });
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return json({ saved: false });
  try {
    const existing = findRecord(sheet, data.sessionId);
    const row = existing ? existing.getRow() : sheet.getLastRow() + 1;
    const previous = existing ? sheet.getRange(row, 1, 1, sessionHeaders.length).getValues()[0] : null;
    if (previous && Number(previous[sessionHeaders.length - 1]) >= data.version) return json({ saved: true });
    const now = new Date();
    const context = previous ? previous.slice(8, sessionHeaders.length - 1).map(value => literal(String(value))) : contextValues(data.context);
    sheet.getRange(row, 1, 1, sessionHeaders.length).setValues([[
      data.sessionId, previous ? previous[1] : now, now,
      data.visibleSeconds, data.pages.length, data.pages.join('\n'), data.pages[0], data.pages[data.pages.length - 1],
      ...context, data.version,
    ]]);
    SpreadsheetApp.flush();
    return json({ saved: true });
  } finally {
    lock.releaseLock();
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

  const book = SpreadsheetApp.openById(bookId);
  if (data.operation === 'session') return saveVisitorSession(book, data);

  const id = data.submissionId;
  if (typeof id !== 'string' || !/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id)) {
    return json({ saved: false });
  }
  const sheet = book.getSheetByName(sheetName);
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
    const existing = findRecord(sheet, id);
    if (existing) {
      const pending = sheet.getRange(existing.getRow(), 7).getValue() === 'Pending';
      return json({ saved: true, notificationPending: pending });
    }

    const row = lastRow + 1;
    const context = contextValues(data.context);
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

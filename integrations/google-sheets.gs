const sheetName = 'Inquiries';
const recipient = 'contact@ingenrx.com';
const headers = ['Submission ID', 'Received at', 'Name', 'Email', 'Organization', 'Message', 'Email status'];

// Run once from the Apps Script editor attached to the private spreadsheet.
function setup() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = book.getSheetByName(sheetName) || book.insertSheet(sheetName);
  const header = sheet.getRange(1, 1, 1, headers.length);
  if (sheet.getLastRow() && header.getValues()[0].join('|') !== headers.join('|')) {
    throw new Error('Use an empty Inquiries tab or restore its original column headings.');
  }
  header.setValues([headers]).setFontWeight('bold');
  sheet.setFrozenRows(1);
  sheet.setColumnWidths(1, headers.length, 160);
  sheet.setColumnWidth(6, 440);
  sheet.getRange('F:F').setWrap(true);
  PropertiesService.getScriptProperties().setProperty('INQUIRY_SPREADSHEET_ID', book.getId());
  // Request mail authorization during setup, without sending an email.
  MailApp.getRemainingDailyQuota();
}

function json(result) {
  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}

function literal(value) {
  return /^[=+\-@\t\r\n]/.test(value) ? "'" + value : value;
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
  const limits = { name: 120, email: 254, organization: 160, message: 4000 };
  if (typeof id !== 'string' || !/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id)) {
    return json({ saved: false });
  }
  for (const [key, limit] of Object.entries(limits)) {
    if (typeof data[key] !== 'string' || !data[key].trim() || data[key].length > limit) {
      return json({ saved: false });
    }
  }
  if (!/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(data.email)) return json({ saved: false });

  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return json({ saved: false });
  try {
    const sheet = SpreadsheetApp.openById(bookId).getSheetByName(sheetName);
    const lastRow = sheet.getLastRow();
    const existing = lastRow > 1
      ? sheet.getRange(2, 1, lastRow - 1, 1).createTextFinder(id).matchEntireCell(true).findNext()
      : null;
    if (existing) return json({ saved: true });

    const row = lastRow + 1;
    sheet.getRange(row, 1, 1, headers.length).setValues([[
      id, new Date(), literal(data.name), literal(data.email), literal(data.organization),
      literal(data.message), 'Pending',
    ]]);
    SpreadsheetApp.flush();

    let emailStatus = 'Sent';
    try {
      MailApp.sendEmail({
        to: recipient,
        replyTo: data.email,
        name: 'INGENrx Website',
        subject: 'New inquiry from the INGENrx website',
        body: `Name: ${data.name}\nEmail: ${data.email}\nOrganization: ${data.organization}\n\n${data.message}`,
      });
    } catch (_) {
      emailStatus = 'Failed';
    }
    sheet.getRange(row, 7).setValue(emailStatus);
    SpreadsheetApp.flush();
    return json({ saved: true });
  } finally {
    lock.releaseLock();
  }
}

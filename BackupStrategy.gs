/**
 * Estratégia utilitária para backup CSV completo da planilha.
 */
const BackupStrategy = {
  /**
   * Cria um backup CSV completo da planilha, nomeado com data/hora, salvo na pasta de backup do Drive.
   * Retorna objeto { success, fileId, fileName, message }
   */
  createCsvBackup: function() {
    try {
      const ss = SpreadsheetApp.openById(CONFIG.SPREADSHEET_ID);
      const now = new Date();
      const timestamp = Utilities.formatDate(now, Session.getScriptTimeZone(), 'yyyyMMdd_HHmms');
      const fileName = `${ss.getName()}_backup_${timestamp}.csv`;
      const backupFolder = DriveApp.getFolderById(CONFIG.BACKUP_FOLDER_ID);

      let csvContent = '';
      ss.getSheets().forEach(sheet => {
        const sheetName = sheet.getName();
        const data = sheet.getDataRange().getValues();
        if (data.length === 0) return;
        csvContent += `# Sheet: ${sheetName}\n`;
        data.forEach(row => {
          csvContent += row.map(cell => `"${cell}"`).join(',') + '\n';
        });
        csvContent += '\n';
      });

      const file = backupFolder.createFile(fileName, csvContent, MimeType.CSV);
      return { success: true, fileId: file.getId(), fileName, message: 'Backup CSV criado com sucesso.' };
    } catch (e) {
      return { success: false, message: 'Falha ao criar backup CSV: ' + e.message };
    }
  }
};

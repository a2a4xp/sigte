/**
 * @file BackupService.gs
 * @description Serviço para gerenciar a criação de backups da planilha.
 */

const BackupService = {
  
  /**
   * Cria um backup completo da planilha em uma nova planilha na pasta raiz do Drive.
   * @returns {{success: boolean, message: string, backupKey?: string}}
   */
  createCsvBackup: function() {
    try {
      const ss = SpreadsheetApp.openById(CONFIG.SPREADSHEET_ID);
      const sheets = ss.getSheets();
      const timestamp = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "yyyy-MM-dd_HH-mm-ss");
      const destinationFolder = DriveApp.getFolderById(CONFIG.BACKUP_FOLDER_ID);

      let backupDetails = [];

      sheets.forEach(sheet => {
        const sheetName = sheet.getName();
        const data = sheet.getDataRange().getValues();

        if (data.length === 0) {
          LoggerService.logEvent('BackupService', LoggerService.LEVELS.INFO, `Aba '${sheetName}' está vazia, pulando backup CSV.`);
          return;
        }

        // Convert data to CSV string
        let csvContent = data.map(row => row.map(cell => {
          // Handle commas and quotes within cells
          let processedCell = String(cell);
          if (processedCell.includes(',') || processedCell.includes('"') || processedCell.includes('\n')) {
            processedCell = '"' + processedCell.replace(/"/g, '""') + '"';
          }
          return processedCell;
        }).join(',')).join('\n');

        const fileName = `${sheetName}_${timestamp}.csv`;
        const file = destinationFolder.createFile(fileName, csvContent, MimeType.CSV);

        backupDetails.push({ sheet: sheetName, fileName: fileName, fileId: file.getId(), fileUrl: file.getUrl() });
        LoggerService.logEvent('BackupService', LoggerService.LEVELS.INFO, `Backup CSV da aba '${sheetName}' criado: ${fileName}.`);
      });

      const message = `Backup CSV completo da planilha criado com sucesso!`;
      LoggerService.logEvent('BackupService', LoggerService.LEVELS.INFO, message, { details: backupDetails });

      return { success: true, message: message, details: backupDetails };
    } catch (e) {
      LoggerService.logEvent('BackupService', LoggerService.LEVELS.ERROR, 'Falha ao criar backup CSV.', { error: e.message, stack: e.stack });
      return { success: false, message: 'Ocorreu um erro ao criar o backup CSV: ' + e.message };
    }
  }
};
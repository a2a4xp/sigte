/**
 * @file BackupService.integrationtest.gs
 * @description Testes de integração para o BackupService.
 * ESTES TESTES MODIFICAM DADOS DIRETAMENTE NA PLANILHA DE TESTE.
 */

const BackupServiceIntegrationTestSuite = {

  _originalConfigId: null,
  _ss: null,
  _backupFolder: null,

  setup: function() {
    if (!TestConfig.TEST_SPREADSHEET_ID) {
      throw new Error("ID da planilha de teste não configurado em TestConfig.gs");
    }
    if (!TestConfig.TEST_BACKUP_FOLDER_ID) {
      throw new Error("ID da pasta de backup de teste não configurado em TestConfig.gs");
    }

    this._originalConfigId = CONFIG.SPREADSHEET_ID;
    CONFIG.SPREADSHEET_ID = TestConfig.TEST_SPREADSHEET_ID;
    CONFIG.BACKUP_FOLDER_ID = TestConfig.TEST_BACKUP_FOLDER_ID; // Redireciona para pasta de teste

    this._ss = SpreadsheetApp.openById(TestConfig.TEST_SPREADSHEET_ID);
    this._backupFolder = DriveApp.getFolderById(TestConfig.TEST_BACKUP_FOLDER_ID);

    // Limpa a pasta de backup de teste antes de cada execução
    const files = this._backupFolder.getFiles();
    while (files.hasNext()) {
      const file = files.next();
      this._backupFolder.removeFile(file);
    }

    // Garante que a planilha de teste tenha pelo menos uma aba com dados
    let sheet = this._ss.getSheetByName(TestConfig.TEST_BACKUP_SHEET_NAME);
    if (!sheet) {
      sheet = this._ss.insertSheet(TestConfig.TEST_BACKUP_SHEET_NAME);
    }
    sheet.clearContents();
    sheet.getRange('A1').setValue('Test Data');
    SpreadsheetApp.flush();
  },

  teardown: function() {
    if (this._originalConfigId) {
      CONFIG.SPREADSHEET_ID = this._originalConfigId;
    }
    // Limpa a pasta de backup de teste após cada execução, apenas se a pasta foi inicializada
    if (this._backupFolder) {
      const files = this._backupFolder.getFiles();
      while (files.hasNext()) {
        const file = files.next();
        this._backupFolder.removeFile(file);
      }
    }
    // Remove a aba de teste criada, se existir
    const testSheet = this._ss.getSheetByName(TestConfig.TEST_BACKUP_SHEET_NAME);
    if (testSheet) {
      this._ss.deleteSheet(testSheet);
    }
  },

  'test: createCsvBackup deve criar um backup CSV completo com sucesso': function() {
    const initialFileCount = this._backupFolder.getFiles().hasNext() ? Array.from(this._backupFolder.getFiles()).length : 0;
    const result = BackupService.createCsvBackup();

    if (!result.success) {
      throw new Error(`createCsvBackup falhou inesperadamente: ${result.message}`);
    }

    const finalFileCount = Array.from(this._backupFolder.getFiles()).length;
    if (finalFileCount <= initialFileCount) {
      throw new Error(`Nenhum arquivo CSV foi criado na pasta de backup. Arquivos iniciais: ${initialFileCount}, Arquivos finais: ${finalFileCount}`);
    }

    // Verifica se os arquivos criados são CSV e têm o nome correto
    const files = this._backupFolder.getFiles();
    let csvFound = false;
    while (files.hasNext()) {
      const file = files.next();
      if (file.getName().endsWith('.csv') && file.getName().includes(this._ss.getName())) {
        csvFound = true;
        break;
      }
    }
    if (!csvFound) {
      throw new Error('Nenhum arquivo CSV com o nome esperado foi encontrado na pasta de backup.');
    }
  },

};

function runBackupServiceIntegrationTests() {
  TestRunner.run('Serviço de Backup (BackupService.gs)', BackupServiceIntegrationTestSuite);
}

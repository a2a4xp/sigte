/**
 * @file CreateMissingSheets.gs
 * @description Script para criar as abas ausentes na planilha do SIG-TE com base na configuração.
 * 
 * INSTRUÇÕES DE USO:
 * 1. No editor do Google Apps Script, certifique-se de que TODAS as alterações foram salvas (ícone de disco não deve estar ativo).
 * 2. No menu superior, clique em "Executar" e selecione a função "createAllMissingSheets".
 * 3. Aguarde a execução e, ao final, clique em "Exibir registros" (View logs) para copiar TODO o log gerado.
 * 4. Compartilhe o log completo para diagnóstico.
 * 5. Após a execução, verifique se todas as abas foram criadas na planilha Google Sheets.
 */

function createAllMissingSheets() {
  const ss = SpreadsheetApp.openById(CONFIG.SPREADSHEET_ID);
  const existingSheetNames = ss.getSheets().map(s => s.getName());
  const missingSheets = [
    "Alunos",
    "Monitores",
    "Incidentes",
    "Secretarios",
    "Escolas",
    "Rotas",
    "Frequência_Ida",
    "Frequência_Volta",
    "Controle_de_Vagas",
    "Ponto_Facultativo",
    "Reposição",
    "Atividade_Extracurricular",
    "Veículos",
    "Logs"
  ];

  Logger.log('Iniciando a criação das abas ausentes...');
  Logger.log('Planilha alvo: ' + ss.getName() + ' (ID: ' + CONFIG.SPREADSHEET_ID + ')');
  Logger.log('Abas existentes: ' + JSON.stringify(existingSheetNames));

  missingSheets.forEach(sheetName => {
    if (existingSheetNames.includes(sheetName)) {
      Logger.log(`Aba '${sheetName}' já existe. Pulando criação.`);
      return;
    }
    // Encontra a chave da planilha no CONFIG.SHEETS para obter os cabeçalhos corretos
    const sheetKey = Object.keys(CONFIG.SHEETS).find(key => CONFIG.SHEETS[key] === sheetName);
    if (sheetKey && CONFIG.HEADERS[sheetKey]) {
      const headers = CONFIG.HEADERS[sheetKey];
      try {
        SheetService.createSheetWithHeaders(sheetName, headers);
        Logger.log(`Aba '${sheetName}' criada com sucesso com cabeçalhos: ${JSON.stringify(headers)}`);
      } catch (e) {
        Logger.log(`Erro ao criar a aba '${sheetName}': ${e.message}`);
      }
    } else {
      Logger.log(`Não foi possível encontrar os cabeçalhos para a aba '${sheetName}' na configuração.`);
    }
  });

  Logger.log('Criação das abas ausentes concluída.');
  // Após a criação, é recomendável verificar a consistência novamente
  const finalReport = SheetService.verifySystemDataConsistency();
  Logger.log('Relatório final de consistência: ' + JSON.stringify(finalReport, null, 2));
  Logger.log('FIM DA EXECUÇÃO DE createAllMissingSheets');
}

/**
 * INSTRUÇÕES PARA O USUÁRIO:
 * - Execute esta função manualmente pelo editor do Apps Script (menu "Executar").
 * - Compartilhe TODO o log gerado após a execução.
 * - Confirme que todas as abas foram criadas na planilha.
 * - Certifique-se de que todas as alterações estão salvas antes de executar.
 */

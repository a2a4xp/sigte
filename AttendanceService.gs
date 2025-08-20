              recordDate,
              inactivationDate: user.inactivationDate,
              message: 'Registro de frequência após inativação do secretário.'
            });
          }
        });
      });
    }

    checkFrequency(CONFIG.SHEETS.FREQUENCIA_IDA, 'Celular_Monitor', 'Celular_Secretario', 'Data_Frequencia');
    checkFrequency(CONFIG.SHEETS.FREQUENCIA_VOLTA, 'Celular_Monitor', 'Celular_Secretario', 'Data_Frequencia');

    // Incidentes
    if (CONFIG.SHEETS.INCIDENTES) {
      const incidentRecords = SheetService.getAllData(CONFIG.SHEETS.INCIDENTES);
      incidentRecords.forEach(record => {
        const recordDate = new Date(record.Data_Incidente || record.Timestamp);
        const monitorCelular = record.Celular_Monitor ? String(record.Celular_Monitor).replace(/\D/g, '') : null;
        const secretaryCelular = record.Celular_Secretario ? String(record.Celular_Secretario).replace(/\D/g, '') : null;

        inactiveMonitors.forEach(user => {
          if (monitorCelular === user.celular && recordDate > user.inactivationDate) {
            inconsistencies.push({
              type: 'Incidente',
              sheet: CONFIG.SHEETS.INCIDENTES,
              userId: user.id,
              celular: user.celular,
              recordDate,
              inactivationDate: user.inactivationDate,
              message: 'Registro de incidente após inativação do monitor.'
            });
          }
        });
        inactiveSecretaries.forEach(user => {
          if (secretaryCelular && secretaryCelular === user.celular && recordDate > user.inactivationDate) {
            inconsistencies.push({
              type: 'Incidente',
              sheet: CONFIG.SHEETS.INCIDENTES,
              userId: user.id,
              celular: user.celular,
              recordDate,
              inactivationDate: user.inactivationDate,
              message: 'Registro de incidente após inativação do secretário.'
            });
          }
        });
      });
    }

    // Eventos (Ponto Facultativo, Reposição, Atividade Extracurricular)
    function checkEventSheet(sheetName, secretaryField, dateField) {
      const records = SheetService.getAllData(sheetName);
      records.forEach(record => {
        const recordDate = new Date(record[dateField]);
        const secretaryCelular = record[secretaryField] ? String(record[secretaryField]).replace(/\D/g, '') : null;
        inactiveSecretaries.forEach(user => {
          if (secretaryCelular && secretaryCelular === user.celular && recordDate > user.inactivationDate) {
            inconsistencies.push({
              type: 'Evento',
              sheet: sheetName,
              userId: user.id,
              celular: user.celular,
              recordDate,
              inactivationDate: user.inactivationDate,
              message: 'Registro de evento após inativação do secretário.'
            });
          }
        });
      });
    }

    checkEventSheet(CONFIG.SHEETS.PONTO_FACULTATIVO, 'Celular_Secretario', 'Data_Ponto_Facultativo');
    checkEventSheet(CONFIG.SHEETS.REPOSICAO, 'Celular_Secretario', 'Data_Reposicao');
    checkEventSheet(CONFIG.SHEETS.ATIVIDADE_EXTRACURRICULAR, 'Celular_Secretario', 'Data_Atividade');

    return { success: true, inconsistencies };
  },

};
// Nenhuma função fantasma detectada para remoção neste arquivo.

# Análise do Projeto SIG-TE (Sistema Integrado de Gestão de Transporte Escolar)

## Visão Geral do Sistema Atual

O SIG-TE é um sistema desenvolvido em Google Apps Script que gerencia o transporte escolar, incluindo cadastro de alunos, monitores, rotas, frequência e eventos. O sistema utiliza Google Sheets como banco de dados e oferece uma interface web para interação.

## Entidades Principais Identificadas

### 1. **Alunos** (Planilha: `Alunos`)
- **Campos**: ID_Aluno, Nome_Completo, CPF, RA_Aluno, ID_Rota, Nome_Acompanhante, Celular_Acompanhante, Status
- **Funcionalidades**: Cadastro, atualização, validação de CPF único, controle de capacidade por rota
- **Relacionamentos**: Vinculado a Rotas, referenciado em Frequência

### 2. **Monitores** (Planilha: `Monitores`)
- **Campos**: ID_Monitor, Nome_Completo, Celular_Monitor, Email, Rota_Atribuida, Status, Data_Cadastro, Observacoes
- **Funcionalidades**: Autenticação, registro de frequência, status ativo/inativo
- **Relacionamentos**: Atribuído a Rotas, registra Frequência

### 3. **Secretários** (Planilha: `Secretarios`)
- **Campos**: ID_Secretario, Nome_Secretario, Celular_Secretario, Email, Nome_Escola, Status
- **Funcionalidades**: Autenticação, gestão de alunos e rotas, registro de eventos
- **Relacionamentos**: Vinculado a Escolas, gerencia múltiplas entidades

### 4. **Escolas** (Planilha: `Escolas`)
- **Campos**: Nome_Escola, Nome_Secretario, Celular_Secretario, Email, Endereco, Status
- **Funcionalidades**: Cadastro de instituições, vinculação com secretários
- **Relacionamentos**: Referenciado em Rotas e Eventos

### 5. **Rotas** (Planilha: `Rotas`)
- **Campos**: ID_Rota, ID_Onibus, Nome_Escola, Turno, Itinerario_Padrao, Celular_Monitor, Dias_da_Semana_1-6, Vagas_Totais_no_Veiculo, Celular_Secretario
- **Funcionalidades**: Definição de itinerários, controle de capacidade, atribuição de monitores
- **Relacionamentos**: Conecta Veículos, Monitores, Escolas e Alunos

### 6. **Veículos** (Planilha: `Veículos`)
- **Campos**: ID_Onibus, Placa, Modelo, Capacidade_Total
- **Funcionalidades**: Cadastro de frota, validação de placa Mercosul
- **Relacionamentos**: Atribuído a Rotas

### 7. **Frequência** (Planilhas: `Frequência_Ida`, `Frequência_Volta`)
- **Campos**: Timestamp, Data_Frequencia, ID_Rota, ID_Monitor, Celular_Monitor, Nome_Aluno, RA_Aluno, Status_Frequencia, Observacoes, Latitude, Longitude, Foto_URL
- **Funcionalidades**: Registro de presença/ausência, geolocalização, fotos
- **Relacionamentos**: Referencia Alunos, Monitores e Rotas

### 8. **Incidentes** (Planilha: `Incidentes`)
- **Campos**: Timestamp, Data_Incidente, Tipo_Incidente, Descricao, Envolvidos
- **Funcionalidades**: Registro de ocorrências, categorização por tipo
- **Relacionamentos**: Pode referenciar Alunos e Rotas

### 9. **Eventos** (Planilhas: `Ponto_Facultativo`, `Reposição`, `Atividade_Extracurricular`)
- **Campos**: Nome_Escola, Data_*, Motivo/Descricao, Celular_Secretario, Status
- **Funcionalidades**: Agendamento de eventos especiais, notificações
- **Relacionamentos**: Vinculado a Escolas e Secretários

### 10. **Logs** (Planilha: `Logs`)
- **Campos**: Timestamp, Level, Service, Message, Details, User
- **Funcionalidades**: Auditoria, monitoramento, debugging
- **Relacionamentos**: Referencia todas as operações do sistema

## Funcionalidades Principais

### 1. **Autenticação e Autorização**
- Sistema de login baseado em celular e senha
- Dois tipos de usuário: Monitores e Secretários
- Permissões diferenciadas por tipo de usuário
- Validação de status ativo/inativo

### 2. **Gestão de Alunos**
- Cadastro completo com validações (CPF, celular)
- Controle de acompanhantes
- Verificação de capacidade da rota
- Upload de fotos via Google Drive
- Informações médicas e contatos de emergência

### 3. **Gestão de Rotas**
- Definição de itinerários e horários
- Controle de capacidade por veículo
- Atribuição de monitores
- Configuração de dias da semana
- Integração com Google Maps

### 4. **Registro de Frequência**
- Marcação de presença/ausência (ida e volta)
- Captura de geolocalização
- Anexo de fotos
- Validação de monitor autorizado
- Histórico completo de frequência

### 5. **Gestão de Eventos**
- Ponto facultativo
- Reposição de aulas
- Atividades extracurriculares
- Agendamento e notificações

### 6. **Relatórios e Dashboard**
- Dashboard avançado com gráficos
- Relatórios de capacidade
- Análise de incidentes
- Estatísticas de frequência
- Exportação de dados

### 7. **Integridade e Monitoramento**
- Verificação automática de consistência
- Detecção de duplicatas
- Validação de relacionamentos
- Sistema de logs completo
- Alertas automáticos

### 8. **Integração com Serviços Google**
- **Google Sheets**: Banco de dados principal
- **Google Drive**: Armazenamento de fotos
- **Google Apps Script**: Runtime e hosting
- **Gemini AI**: Geração de relatórios inteligentes

## Fluxo de Autenticação

1. **Login**: Usuário informa celular e senha
2. **Validação**: Sistema verifica nas planilhas de Monitores/Secretários
3. **Autorização**: Verifica status ativo e permissões
4. **Sessão**: Mantém contexto do usuário para operações

## Arquitetura Atual

```
Frontend (HTML/JS) → Google Apps Script → Google Sheets
                                      ↓
                                 Google Drive (fotos)
                                      ↓
                                 Gemini AI (relatórios)
```

## Pontos Fortes do Sistema Atual

1. **Completude Funcional**: Sistema muito completo com todas as funcionalidades necessárias
2. **Validações Robustas**: Múltiplas camadas de validação de dados
3. **Auditoria Completa**: Sistema de logs detalhado
4. **Integridade de Dados**: Verificações automáticas de consistência
5. **Interface Rica**: Dashboard avançado com gráficos
6. **Integração IA**: Uso do Gemini para relatórios inteligentes

## Limitações Identificadas

1. **Escalabilidade**: Google Sheets tem limitações de performance
2. **Concorrência**: Problemas com múltiplos usuários simultâneos
3. **Backup**: Dependência do Google Drive para backup
4. **Offline**: Não funciona sem conexão
5. **Mobile**: Interface não otimizada para dispositivos móveis
6. **APIs**: Limitado às APIs do Google

## Oportunidades de Melhoria com Supabase

1. **Performance**: PostgreSQL oferece melhor performance que Sheets
2. **Real-time**: Atualizações em tempo real nativas
3. **Escalabilidade**: Suporte a milhares de usuários simultâneos
4. **Mobile**: SDKs nativos para React Native/Flutter
5. **APIs**: RESTful APIs automáticas
6. **Segurança**: Row Level Security (RLS) nativo
7. **Backup**: Backups automáticos e point-in-time recovery
8. **Edge Functions**: Processamento serverless
9. **Storage**: Armazenamento de arquivos integrado
10. **Auth**: Sistema de autenticação mais robusto


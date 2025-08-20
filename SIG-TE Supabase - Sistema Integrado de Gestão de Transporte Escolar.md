# SIG-TE Supabase - Sistema Integrado de Gestão de Transporte Escolar

## Visão Geral

Este projeto é uma modernização completa do SIG-TE (Sistema Integrado de Gestão de Transporte Escolar), migrando de Google Apps Script + Google Sheets para uma arquitetura moderna baseada em Supabase + PostgreSQL.

## Funcionalidades Principais

### 🎯 Gestão de Usuários
- **Monitores**: Responsáveis pelo registro de frequência e incidentes
- **Secretários**: Gestão completa de alunos, rotas e eventos
- **Autenticação**: Sistema robusto com Supabase Auth
- **Permissões**: Row Level Security (RLS) para isolamento de dados

### 🚌 Gestão de Transporte
- **Veículos**: Cadastro completo da frota escolar
- **Rotas**: Definição de itinerários, horários e capacidades
- **Monitoramento**: Controle de ocupação e otimização

### 👥 Gestão de Alunos
- **Cadastro Completo**: Dados pessoais, responsáveis, contatos de emergência
- **Validações**: CPF único, capacidade de rota, dados obrigatórios
- **Relacionamentos**: Vinculação automática com rotas e escolas

### 📋 Registro de Frequência
- **Ida e Volta**: Controle separado para cada viagem
- **Geolocalização**: Registro opcional de coordenadas
- **Fotos**: Upload de evidências via Supabase Storage
- **Histórico**: Consulta completa de frequência por período

### 🚨 Gestão de Incidentes
- **Categorização**: Atraso, acidente, problema mecânico, comportamental
- **Gravidade**: Escala de 1-5 para priorização
- **Rastreamento**: Status de abertura até resolução
- **Relatórios**: Análise de tendências e padrões

### 📅 Gestão de Eventos
- **Tipos**: Ponto facultativo, reposição, atividade extracurricular
- **Agendamento**: Planejamento antecipado com notificações
- **Recursos**: Controle de ônibus e alunos necessários

### 📊 Dashboard e Relatórios
- **Tempo Real**: Atualizações automáticas via Supabase Realtime
- **Gráficos**: Visualizações interativas de dados
- **Métricas**: KPIs de ocupação, frequência e incidentes
- **Exportação**: Relatórios em PDF, Excel e CSV

### 🔔 Sistema de Notificações
- **Tempo Real**: Alertas instantâneos para eventos críticos
- **Personalização**: Notificações por tipo de usuário
- **Histórico**: Controle de leitura e arquivamento

## Arquitetura Técnica

### Backend - Supabase
- **Database**: PostgreSQL com extensões PostGIS
- **Auth**: Autenticação JWT com RLS
- **Storage**: Armazenamento de fotos e documentos
- **Realtime**: WebSocket para atualizações em tempo real
- **Edge Functions**: Lógica de negócio serverless

### Frontend - Next.js (Recomendado)
- **Framework**: Next.js 14 com App Router
- **UI**: Tailwind CSS + Shadcn/ui
- **State**: Zustand para gerenciamento de estado
- **Forms**: React Hook Form + Zod para validação
- **Charts**: Recharts para visualizações

### Segurança
- **RLS**: Row Level Security em todas as tabelas
- **Políticas**: Isolamento por escola e tipo de usuário
- **Auditoria**: Log completo de todas as operações
- **Validações**: Constraints de banco e validações de aplicação

## Estrutura do Banco de Dados

### Tabelas Principais
1. **escolas** - Instituições de ensino
2. **usuarios** - Monitores e secretários unificados
3. **veiculos** - Frota de transporte escolar
4. **rotas** - Itinerários e configurações
5. **alunos** - Estudantes cadastrados
6. **frequencia** - Registros de presença/ausência
7. **incidentes** - Ocorrências e problemas
8. **eventos** - Atividades especiais agendadas
9. **controle_vagas** - Monitoramento de capacidade
10. **logs_sistema** - Auditoria completa
11. **configuracoes_sistema** - Parâmetros globais
12. **notificacoes** - Sistema de alertas

### Views Otimizadas
- **view_alunos_completo** - Dados completos de alunos com relacionamentos
- **view_frequencia_completo** - Frequência com informações contextuais
- **view_rotas_ocupacao** - Análise de ocupação em tempo real

### Triggers e Funções
- **Auto-incremento**: Códigos sequenciais automáticos
- **Auditoria**: Log automático de mudanças
- **Validações**: Capacidade de rota e integridade
- **Timestamps**: Controle automático de created_at/updated_at

## Instalação e Configuração

### 1. Configuração do Supabase

```bash
# 1. Criar projeto no Supabase
# 2. Executar scripts SQL na ordem:
```

1. **database_schema.sql** - Estrutura completa do banco
2. **rls_policies.sql** - Políticas de segurança
3. **sample_data.sql** - Dados de exemplo (opcional)

### 2. Configuração do Frontend

```bash
# Criar projeto Next.js
npx create-next-app@latest sig-te-frontend --typescript --tailwind --app

# Instalar dependências do Supabase
npm install @supabase/supabase-js @supabase/auth-helpers-nextjs

# Instalar dependências de UI
npm install @radix-ui/react-* lucide-react recharts

# Configurar variáveis de ambiente
cp .env.example .env.local
```

### 3. Variáveis de Ambiente

```env
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
```

## Migração de Dados

### Script de Migração do Google Sheets

```javascript
// migration/migrate-from-sheets.js
const migrateFromSheets = async () => {
    // 1. Exportar dados das Google Sheets
    const sheetsData = await exportGoogleSheets();
    
    // 2. Transformar dados para formato Supabase
    const transformedData = transformData(sheetsData);
    
    // 3. Inserir no Supabase
    await insertToSupabase(transformedData);
    
    // 4. Validar migração
    await validateMigration();
};
```

### Validação Pós-Migração
- Contagem de registros por tabela
- Verificação de integridade referencial
- Teste de políticas RLS
- Validação de dados críticos

## Funcionalidades Avançadas

### 1. Real-time Dashboard
```javascript
// Exemplo de subscription para atualizações em tempo real
const subscription = supabase
    .channel('dashboard')
    .on('postgres_changes', 
        { event: '*', schema: 'public', table: 'frequencia' },
        (payload) => updateDashboard(payload)
    )
    .subscribe();
```

### 2. Geolocalização
```javascript
// Registro de frequência com localização
const recordAttendance = async (studentId, location) => {
    const { data, error } = await supabase
        .from('frequencia')
        .insert({
            aluno_id: studentId,
            latitude: location.lat,
            longitude: location.lng,
            // ... outros campos
        });
};
```

### 3. Upload de Fotos
```javascript
// Upload para Supabase Storage
const uploadPhoto = async (file, studentId) => {
    const fileName = `students/${studentId}/${Date.now()}.jpg`;
    const { data, error } = await supabase.storage
        .from('photos')
        .upload(fileName, file);
    
    return data?.path;
};
```

## Políticas de Segurança (RLS)

### Monitores
- Podem ver apenas dados das suas rotas
- Podem registrar frequência apenas nas suas rotas
- Podem criar incidentes relacionados às suas rotas

### Secretários
- Podem ver todos os dados da sua escola
- Podem gerenciar alunos, rotas e eventos da escola
- Podem ver relatórios consolidados da escola

### Exemplos de Políticas

```sql
-- Monitores só veem alunos das suas rotas
CREATE POLICY "monitores_can_view_route_students" ON alunos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        is_route_monitor(rota_id)
    );

-- Secretários veem alunos da sua escola
CREATE POLICY "secretarios_can_view_school_students" ON alunos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = alunos.rota_id 
            AND r.escola_id = get_user_school()
        )
    );
```

## Performance e Otimização

### Índices Estratégicos
- Índices compostos para consultas frequentes
- Índices parciais para dados ativos
- Índices GIN para arrays e JSONB

### Consultas Otimizadas
- Views materializadas para relatórios
- Agregações pré-calculadas
- Paginação eficiente

### Caching
- Cache de consultas frequentes
- Cache de sessão de usuário
- Cache de configurações do sistema

## Monitoramento e Logs

### Sistema de Logs
- Log automático de todas as operações CRUD
- Rastreamento de usuário e timestamp
- Detalhes em formato JSONB para flexibilidade

### Métricas de Sistema
- Contadores de uso por funcionalidade
- Tempo de resposta de operações críticas
- Alertas para anomalias

### Auditoria
- Trilha completa de auditoria
- Relatórios de conformidade
- Backup automático de logs

## Roadmap de Desenvolvimento

### Fase 1: Core System (4-6 semanas)
- [x] Estrutura do banco de dados
- [x] Políticas de segurança (RLS)
- [ ] API básica com Supabase
- [ ] Interface de autenticação
- [ ] CRUD básico para todas entidades

### Fase 2: Funcionalidades Avançadas (3-4 semanas)
- [ ] Dashboard em tempo real
- [ ] Sistema de notificações
- [ ] Upload de fotos
- [ ] Geolocalização
- [ ] Relatórios básicos

### Fase 3: Otimizações (2-3 semanas)
- [ ] Performance tuning
- [ ] Cache strategies
- [ ] Mobile responsiveness
- [ ] PWA features

### Fase 4: Integrações (2-3 semanas)
- [ ] WhatsApp API para notificações
- [ ] Google Maps integration
- [ ] Email automation
- [ ] Backup strategies

## Contribuição

### Estrutura de Commits
```
feat: adiciona nova funcionalidade
fix: corrige bug
docs: atualiza documentação
style: formatação de código
refactor: refatoração sem mudança de funcionalidade
test: adiciona ou corrige testes
chore: tarefas de manutenção
```

### Pull Request Guidelines
1. Fork do repositório
2. Branch feature/fix específica
3. Testes unitários obrigatórios
4. Documentação atualizada
5. Review de código

## Suporte e Documentação

### Links Úteis
- [Documentação Supabase](https://supabase.com/docs)
- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### Contato
- **Email**: suporte@sig-te.com
- **Issues**: GitHub Issues
- **Discussões**: GitHub Discussions

## Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

**SIG-TE Supabase** - Modernizando o transporte escolar com tecnologia de ponta! 🚌✨


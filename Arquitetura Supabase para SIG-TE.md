# Arquitetura Supabase para SIG-TE

## Visão Geral da Nova Arquitetura

```
Frontend (React/Next.js) → Supabase API → PostgreSQL
                        ↓
                   Supabase Auth
                        ↓
                   Supabase Storage
                        ↓
                   Edge Functions
                        ↓
                   Real-time Subscriptions
```

## Esquema do Banco de Dados PostgreSQL

### 1. **Tabela: escolas**
```sql
CREATE TABLE escolas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nome_escola VARCHAR(255) NOT NULL UNIQUE,
    endereco TEXT,
    status VARCHAR(20) DEFAULT 'ATIVO' CHECK (status IN ('ATIVO', 'INATIVO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 2. **Tabela: usuarios** (Unificada para Monitores e Secretários)
```sql
CREATE TABLE usuarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    celular VARCHAR(15) UNIQUE NOT NULL,
    nome_completo VARCHAR(255) NOT NULL,
    tipo_usuario VARCHAR(20) NOT NULL CHECK (tipo_usuario IN ('MONITOR', 'SECRETARIO')),
    escola_id UUID REFERENCES escolas(id),
    status VARCHAR(20) DEFAULT 'ATIVO' CHECK (status IN ('ATIVO', 'INATIVO')),
    observacoes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3. **Tabela: veiculos**
```sql
CREATE TABLE veiculos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    placa VARCHAR(8) UNIQUE NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    capacidade_total INTEGER NOT NULL CHECK (capacidade_total > 0),
    status VARCHAR(20) DEFAULT 'ATIVO' CHECK (status IN ('ATIVO', 'INATIVO', 'MANUTENCAO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 4. **Tabela: rotas**
```sql
CREATE TABLE rotas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_rota VARCHAR(50) UNIQUE NOT NULL,
    escola_id UUID NOT NULL REFERENCES escolas(id),
    veiculo_id UUID NOT NULL REFERENCES veiculos(id),
    monitor_id UUID NOT NULL REFERENCES usuarios(id),
    turno VARCHAR(20) NOT NULL CHECK (turno IN ('MANHA', 'TARDE', 'NOITE')),
    itinerario_padrao TEXT,
    link_google_maps TEXT,
    dias_semana INTEGER[] DEFAULT '{1,2,3,4,5}', -- 1=Segunda, 7=Domingo
    vagas_totais INTEGER NOT NULL,
    observacoes TEXT,
    status VARCHAR(20) DEFAULT 'ATIVO' CHECK (status IN ('ATIVO', 'INATIVO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 5. **Tabela: alunos**
```sql
CREATE TABLE alunos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nome_completo VARCHAR(255) NOT NULL,
    cpf VARCHAR(11) UNIQUE,
    ra_aluno VARCHAR(50) UNIQUE NOT NULL,
    rota_id UUID NOT NULL REFERENCES rotas(id),
    endereco TEXT,
    nome_acompanhante VARCHAR(255),
    celular_responsavel VARCHAR(15) NOT NULL,
    contato_emergencia_nome VARCHAR(255),
    contato_emergencia_telefone VARCHAR(15),
    informacoes_medicas TEXT,
    foto_url TEXT,
    status VARCHAR(20) DEFAULT 'ATIVO' CHECK (status IN ('ATIVO', 'INATIVO', 'TRANSFERIDO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 6. **Tabela: frequencia**
```sql
CREATE TABLE frequencia (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    aluno_id UUID NOT NULL REFERENCES alunos(id),
    rota_id UUID NOT NULL REFERENCES rotas(id),
    monitor_id UUID NOT NULL REFERENCES usuarios(id),
    data_frequencia DATE NOT NULL,
    tipo_viagem VARCHAR(10) NOT NULL CHECK (tipo_viagem IN ('IDA', 'VOLTA')),
    status_frequencia VARCHAR(20) NOT NULL CHECK (status_frequencia IN ('PRESENTE', 'AUSENTE')),
    observacoes TEXT,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    foto_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(aluno_id, data_frequencia, tipo_viagem)
);
```

### 7. **Tabela: incidentes**
```sql
CREATE TABLE incidentes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_incidente DATE NOT NULL,
    tipo_incidente VARCHAR(50) NOT NULL CHECK (tipo_incidente IN ('ATRASO', 'ACIDENTE', 'PROBLEMA_MECANICO', 'COMPORTAMENTAL')),
    descricao TEXT NOT NULL,
    rota_id UUID REFERENCES rotas(id),
    veiculo_id UUID REFERENCES veiculos(id),
    monitor_id UUID REFERENCES usuarios(id),
    envolvidos TEXT[], -- Array de IDs ou nomes
    status VARCHAR(20) DEFAULT 'ABERTO' CHECK (status IN ('ABERTO', 'EM_ANDAMENTO', 'RESOLVIDO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 8. **Tabela: eventos**
```sql
CREATE TABLE eventos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    escola_id UUID NOT NULL REFERENCES escolas(id),
    secretario_id UUID NOT NULL REFERENCES usuarios(id),
    tipo_evento VARCHAR(30) NOT NULL CHECK (tipo_evento IN ('PONTO_FACULTATIVO', 'REPOSICAO', 'ATIVIDADE_EXTRACURRICULAR')),
    titulo VARCHAR(255) NOT NULL,
    descricao TEXT,
    data_evento DATE NOT NULL,
    destino VARCHAR(255), -- Para atividades extracurriculares
    quantidade_onibus INTEGER, -- Para reposições
    quantidade_alunos INTEGER, -- Para atividades
    link_itinerario TEXT,
    status VARCHAR(20) DEFAULT 'AGENDADO' CHECK (status IN ('AGENDADO', 'CONFIRMADO', 'CANCELADO', 'REALIZADO')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 9. **Tabela: logs_sistema**
```sql
CREATE TABLE logs_sistema (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    usuario_id UUID REFERENCES usuarios(id),
    nivel VARCHAR(10) NOT NULL CHECK (nivel IN ('INFO', 'WARN', 'ERROR')),
    servico VARCHAR(100) NOT NULL,
    mensagem TEXT NOT NULL,
    detalhes JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## Políticas de Row Level Security (RLS)

### 1. **Política para Monitores**
```sql
-- Monitores só podem ver dados das suas rotas
CREATE POLICY monitor_rota_policy ON frequencia
    FOR ALL TO authenticated
    USING (
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = frequencia.rota_id 
            AND r.monitor_id = auth.uid()
        )
    );
```

### 2. **Política para Secretários**
```sql
-- Secretários podem ver dados da sua escola
CREATE POLICY secretario_escola_policy ON alunos
    FOR ALL TO authenticated
    USING (
        EXISTS (
            SELECT 1 FROM rotas r 
            JOIN escolas e ON r.escola_id = e.id
            JOIN usuarios u ON u.escola_id = e.id
            WHERE r.id = alunos.rota_id 
            AND u.id = auth.uid()
            AND u.tipo_usuario = 'SECRETARIO'
        )
    );
```

## Funcionalidades Supabase Utilizadas

### 1. **Supabase Auth**
- Autenticação por email/senha
- Perfis de usuário customizados
- JWT tokens automáticos
- Políticas RLS baseadas em auth.uid()

### 2. **Supabase Database**
- PostgreSQL com extensões
- Triggers automáticos para updated_at
- Validações de constraint
- Índices otimizados

### 3. **Supabase Storage**
- Armazenamento de fotos de alunos
- Políticas de acesso por usuário
- Redimensionamento automático
- CDN global

### 4. **Supabase Realtime**
- Atualizações em tempo real para frequência
- Notificações de novos incidentes
- Dashboard com dados live
- Sincronização entre dispositivos

### 5. **Edge Functions**
- Validações complexas de negócio
- Integração com APIs externas
- Processamento de relatórios
- Notificações automáticas

## Migração de Dados

### 1. **Estratégia de Migração**
```javascript
// Script de migração das Google Sheets para Supabase
const migrarDados = async () => {
    // 1. Migrar Escolas
    const escolas = await lerGoogleSheets('Escolas');
    await inserirSupabase('escolas', escolas);
    
    // 2. Migrar Usuários (Monitores + Secretários)
    const monitores = await lerGoogleSheets('Monitores');
    const secretarios = await lerGoogleSheets('Secretarios');
    await migrarUsuarios([...monitores, ...secretarios]);
    
    // 3. Migrar Veículos
    const veiculos = await lerGoogleSheets('Veículos');
    await inserirSupabase('veiculos', veiculos);
    
    // 4. Migrar Rotas
    const rotas = await lerGoogleSheets('Rotas');
    await migrarRotas(rotas);
    
    // 5. Migrar Alunos
    const alunos = await lerGoogleSheets('Alunos');
    await migrarAlunos(alunos);
    
    // 6. Migrar Frequência
    await migrarFrequencia();
    
    // 7. Migrar Incidentes e Eventos
    await migrarIncidentes();
    await migrarEventos();
};
```

### 2. **Validação Pós-Migração**
- Contagem de registros por tabela
- Verificação de integridade referencial
- Teste de políticas RLS
- Validação de dados críticos

## Stack Tecnológico Recomendado

### Frontend
- **Framework**: Next.js 14 com App Router
- **UI Library**: Tailwind CSS + Shadcn/ui
- **State Management**: Zustand
- **Forms**: React Hook Form + Zod
- **Charts**: Recharts ou Chart.js

### Backend
- **Database**: Supabase PostgreSQL
- **Auth**: Supabase Auth
- **Storage**: Supabase Storage
- **Real-time**: Supabase Realtime
- **Functions**: Supabase Edge Functions

### DevOps
- **Hosting**: Vercel (Frontend) + Supabase (Backend)
- **CI/CD**: GitHub Actions
- **Monitoring**: Supabase Dashboard + Sentry
- **Backup**: Supabase automated backups

## Funcionalidades Avançadas

### 1. **Dashboard em Tempo Real**
- Gráficos atualizados automaticamente
- Notificações push para eventos críticos
- Métricas de performance em tempo real

### 2. **Mobile App (Opcional)**
- React Native com Supabase SDK
- Offline-first com sincronização
- Notificações push nativas
- Geolocalização para frequência

### 3. **Relatórios Inteligentes**
- Integração com OpenAI/Anthropic
- Análise preditiva de frequência
- Otimização automática de rotas
- Alertas proativos

### 4. **Integrações Externas**
- WhatsApp Business API para notificações
- Google Maps API para otimização de rotas
- SMS para alertas críticos
- Email automático para relatórios

## Cronograma de Implementação

### Fase 1: Setup e Migração (1-2 semanas)
- Configuração do projeto Supabase
- Criação do esquema de banco
- Migração dos dados existentes
- Configuração de RLS

### Fase 2: Backend e APIs (1-2 semanas)
- Edge Functions para lógica de negócio
- Configuração de Storage
- Implementação de Real-time
- Testes de integração

### Fase 3: Frontend Base (2-3 semanas)
- Setup do Next.js
- Autenticação e autorização
- CRUD básico para todas entidades
- Dashboard inicial

### Fase 4: Funcionalidades Avançadas (2-3 semanas)
- Dashboard avançado com gráficos
- Sistema de relatórios
- Notificações em tempo real
- Otimizações de performance

### Fase 5: Testes e Deploy (1 semana)
- Testes end-to-end
- Deploy em produção
- Documentação
- Treinamento dos usuários


-- SIG-TE Database Schema for Supabase
-- Sistema Integrado de Gestão de Transporte Escolar

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- Create custom types
CREATE TYPE user_type AS ENUM ('MONITOR', 'SECRETARIO');
CREATE TYPE status_type AS ENUM ('ATIVO', 'INATIVO');
CREATE TYPE vehicle_status AS ENUM ('ATIVO', 'INATIVO', 'MANUTENCAO');
CREATE TYPE shift_type AS ENUM ('MANHA', 'TARDE', 'NOITE');
CREATE TYPE trip_type AS ENUM ('IDA', 'VOLTA');
CREATE TYPE attendance_status AS ENUM ('PRESENTE', 'AUSENTE');
CREATE TYPE incident_type AS ENUM ('ATRASO', 'ACIDENTE', 'PROBLEMA_MECANICO', 'COMPORTAMENTAL');
CREATE TYPE incident_status AS ENUM ('ABERTO', 'EM_ANDAMENTO', 'RESOLVIDO');
CREATE TYPE event_type AS ENUM ('PONTO_FACULTATIVO', 'REPOSICAO', 'ATIVIDADE_EXTRACURRICULAR');
CREATE TYPE event_status AS ENUM ('AGENDADO', 'CONFIRMADO', 'CANCELADO', 'REALIZADO');
CREATE TYPE log_level AS ENUM ('INFO', 'WARN', 'ERROR');
CREATE TYPE student_status AS ENUM ('ATIVO', 'INATIVO', 'TRANSFERIDO');

-- 1. Tabela: escolas
CREATE TABLE escolas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nome_escola VARCHAR(255) NOT NULL UNIQUE,
    endereco TEXT,
    telefone VARCHAR(15),
    email VARCHAR(255),
    status status_type DEFAULT 'ATIVO',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Tabela: usuarios (Unificada para Monitores e Secretários)
CREATE TABLE usuarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    celular VARCHAR(15) UNIQUE NOT NULL,
    nome_completo VARCHAR(255) NOT NULL,
    tipo_usuario user_type NOT NULL,
    escola_id UUID REFERENCES escolas(id),
    status status_type DEFAULT 'ATIVO',
    observacoes TEXT,
    data_cadastro DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Tabela: veiculos
CREATE TABLE veiculos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_veiculo VARCHAR(50) UNIQUE NOT NULL,
    placa VARCHAR(8) UNIQUE NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    capacidade_total INTEGER NOT NULL CHECK (capacidade_total > 0),
    ano_fabricacao INTEGER,
    cor VARCHAR(50),
    status vehicle_status DEFAULT 'ATIVO',
    observacoes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Tabela: rotas
CREATE TABLE rotas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_rota VARCHAR(50) UNIQUE NOT NULL,
    nome_rota VARCHAR(255) NOT NULL,
    escola_id UUID NOT NULL REFERENCES escolas(id),
    veiculo_id UUID NOT NULL REFERENCES veiculos(id),
    monitor_id UUID NOT NULL REFERENCES usuarios(id),
    turno shift_type NOT NULL,
    itinerario_padrao TEXT,
    link_google_maps TEXT,
    dias_semana INTEGER[] DEFAULT '{1,2,3,4,5}', -- 1=Segunda, 7=Domingo
    vagas_totais INTEGER NOT NULL,
    observacoes TEXT,
    status status_type DEFAULT 'ATIVO',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT valid_dias_semana CHECK (
        array_length(dias_semana, 1) > 0 AND
        NOT EXISTS (
            SELECT 1 FROM unnest(dias_semana) AS dia 
            WHERE dia < 1 OR dia > 7
        )
    ),
    CONSTRAINT valid_monitor_type CHECK (
        EXISTS (
            SELECT 1 FROM usuarios u 
            WHERE u.id = monitor_id AND u.tipo_usuario = 'MONITOR'
        )
    )
);

-- 5. Tabela: alunos
CREATE TABLE alunos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_aluno VARCHAR(50) UNIQUE NOT NULL,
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
    data_nascimento DATE,
    status student_status DEFAULT 'ATIVO',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT valid_cpf CHECK (cpf IS NULL OR length(cpf) = 11),
    CONSTRAINT valid_celular CHECK (length(celular_responsavel) >= 10)
);

-- 6. Tabela: frequencia
CREATE TABLE frequencia (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    aluno_id UUID NOT NULL REFERENCES alunos(id),
    rota_id UUID NOT NULL REFERENCES rotas(id),
    monitor_id UUID NOT NULL REFERENCES usuarios(id),
    data_frequencia DATE NOT NULL,
    tipo_viagem trip_type NOT NULL,
    status_frequencia attendance_status NOT NULL,
    observacoes TEXT,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    foto_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Unique constraint para evitar duplicatas
    UNIQUE(aluno_id, data_frequencia, tipo_viagem)
);

-- 7. Tabela: incidentes
CREATE TABLE incidentes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_incidente VARCHAR(50) UNIQUE NOT NULL,
    data_incidente DATE NOT NULL,
    tipo_incidente incident_type NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    descricao TEXT NOT NULL,
    rota_id UUID REFERENCES rotas(id),
    veiculo_id UUID REFERENCES veiculos(id),
    monitor_id UUID REFERENCES usuarios(id),
    alunos_envolvidos UUID[], -- Array de IDs de alunos
    gravidade INTEGER DEFAULT 1 CHECK (gravidade BETWEEN 1 AND 5),
    status incident_status DEFAULT 'ABERTO',
    resolucao TEXT,
    resolvido_por UUID REFERENCES usuarios(id),
    data_resolucao TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 8. Tabela: eventos
CREATE TABLE eventos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo_evento VARCHAR(50) UNIQUE NOT NULL,
    escola_id UUID NOT NULL REFERENCES escolas(id),
    secretario_id UUID NOT NULL REFERENCES usuarios(id),
    tipo_evento event_type NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    descricao TEXT,
    data_evento DATE NOT NULL,
    hora_inicio TIME,
    hora_fim TIME,
    destino VARCHAR(255), -- Para atividades extracurriculares
    quantidade_onibus INTEGER, -- Para reposições
    quantidade_alunos INTEGER, -- Para atividades
    link_itinerario TEXT,
    observacoes TEXT,
    status event_status DEFAULT 'AGENDADO',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT valid_secretario_type CHECK (
        EXISTS (
            SELECT 1 FROM usuarios u 
            WHERE u.id = secretario_id AND u.tipo_usuario = 'SECRETARIO'
        )
    ),
    CONSTRAINT valid_data_evento CHECK (data_evento >= CURRENT_DATE)
);

-- 9. Tabela: controle_vagas
CREATE TABLE controle_vagas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rota_id UUID NOT NULL REFERENCES rotas(id),
    data_controle DATE NOT NULL,
    vagas_ocupadas INTEGER NOT NULL DEFAULT 0,
    vagas_disponiveis INTEGER NOT NULL,
    alunos_presentes UUID[],
    observacoes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(rota_id, data_controle)
);

-- 10. Tabela: logs_sistema
CREATE TABLE logs_sistema (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    usuario_id UUID REFERENCES usuarios(id),
    nivel log_level NOT NULL,
    servico VARCHAR(100) NOT NULL,
    acao VARCHAR(100) NOT NULL,
    mensagem TEXT NOT NULL,
    detalhes JSONB,
    ip_address INET,
    user_agent TEXT,
    tabela_afetada VARCHAR(100),
    registro_id UUID,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 11. Tabela: configuracoes_sistema
CREATE TABLE configuracoes_sistema (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chave VARCHAR(100) UNIQUE NOT NULL,
    valor TEXT NOT NULL,
    descricao TEXT,
    tipo_valor VARCHAR(20) DEFAULT 'string' CHECK (tipo_valor IN ('string', 'number', 'boolean', 'json')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 12. Tabela: notificacoes
CREATE TABLE notificacoes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    usuario_id UUID NOT NULL REFERENCES usuarios(id),
    titulo VARCHAR(255) NOT NULL,
    mensagem TEXT NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    lida BOOLEAN DEFAULT FALSE,
    data_leitura TIMESTAMP WITH TIME ZONE,
    metadados JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX idx_usuarios_email ON usuarios(email);
CREATE INDEX idx_usuarios_celular ON usuarios(celular);
CREATE INDEX idx_usuarios_tipo ON usuarios(tipo_usuario);
CREATE INDEX idx_usuarios_escola ON usuarios(escola_id);
CREATE INDEX idx_usuarios_status ON usuarios(status);

CREATE INDEX idx_alunos_cpf ON alunos(cpf);
CREATE INDEX idx_alunos_ra ON alunos(ra_aluno);
CREATE INDEX idx_alunos_rota ON alunos(rota_id);
CREATE INDEX idx_alunos_status ON alunos(status);

CREATE INDEX idx_rotas_escola ON rotas(escola_id);
CREATE INDEX idx_rotas_veiculo ON rotas(veiculo_id);
CREATE INDEX idx_rotas_monitor ON rotas(monitor_id);
CREATE INDEX idx_rotas_status ON rotas(status);

CREATE INDEX idx_frequencia_aluno ON frequencia(aluno_id);
CREATE INDEX idx_frequencia_rota ON frequencia(rota_id);
CREATE INDEX idx_frequencia_data ON frequencia(data_frequencia);
CREATE INDEX idx_frequencia_monitor ON frequencia(monitor_id);

CREATE INDEX idx_incidentes_data ON incidentes(data_incidente);
CREATE INDEX idx_incidentes_tipo ON incidentes(tipo_incidente);
CREATE INDEX idx_incidentes_status ON incidentes(status);
CREATE INDEX idx_incidentes_rota ON incidentes(rota_id);

CREATE INDEX idx_eventos_escola ON eventos(escola_id);
CREATE INDEX idx_eventos_data ON eventos(data_evento);
CREATE INDEX idx_eventos_tipo ON eventos(tipo_evento);
CREATE INDEX idx_eventos_status ON eventos(status);

CREATE INDEX idx_logs_usuario ON logs_sistema(usuario_id);
CREATE INDEX idx_logs_nivel ON logs_sistema(nivel);
CREATE INDEX idx_logs_data ON logs_sistema(created_at);
CREATE INDEX idx_logs_servico ON logs_sistema(servico);

CREATE INDEX idx_notificacoes_usuario ON notificacoes(usuario_id);
CREATE INDEX idx_notificacoes_lida ON notificacoes(lida);
CREATE INDEX idx_notificacoes_data ON notificacoes(created_at);

-- Create triggers for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_escolas_updated_at BEFORE UPDATE ON escolas FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_usuarios_updated_at BEFORE UPDATE ON usuarios FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_veiculos_updated_at BEFORE UPDATE ON veiculos FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_rotas_updated_at BEFORE UPDATE ON rotas FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_alunos_updated_at BEFORE UPDATE ON alunos FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_incidentes_updated_at BEFORE UPDATE ON incidentes FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_eventos_updated_at BEFORE UPDATE ON eventos FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_controle_vagas_updated_at BEFORE UPDATE ON controle_vagas FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_configuracoes_sistema_updated_at BEFORE UPDATE ON configuracoes_sistema FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function to generate sequential codes
CREATE OR REPLACE FUNCTION generate_sequential_code(prefix TEXT, table_name TEXT, column_name TEXT)
RETURNS TEXT AS $$
DECLARE
    next_number INTEGER;
    new_code TEXT;
BEGIN
    EXECUTE format('SELECT COALESCE(MAX(CAST(SUBSTRING(%I FROM %s) AS INTEGER)), 0) + 1 FROM %I WHERE %I LIKE %L',
                   column_name, length(prefix) + 1, table_name, column_name, prefix || '%')
    INTO next_number;
    
    new_code := prefix || LPAD(next_number::TEXT, 4, '0');
    RETURN new_code;
END;
$$ LANGUAGE plpgsql;

-- Create triggers for auto-generating codes
CREATE OR REPLACE FUNCTION auto_generate_codigo_aluno()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.codigo_aluno IS NULL OR NEW.codigo_aluno = '' THEN
        NEW.codigo_aluno := generate_sequential_code('ALU-', 'alunos', 'codigo_aluno');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_auto_codigo_aluno
    BEFORE INSERT ON alunos
    FOR EACH ROW
    EXECUTE FUNCTION auto_generate_codigo_aluno();

CREATE OR REPLACE FUNCTION auto_generate_codigo_veiculo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.codigo_veiculo IS NULL OR NEW.codigo_veiculo = '' THEN
        NEW.codigo_veiculo := generate_sequential_code('VEI-', 'veiculos', 'codigo_veiculo');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_auto_codigo_veiculo
    BEFORE INSERT ON veiculos
    FOR EACH ROW
    EXECUTE FUNCTION auto_generate_codigo_veiculo();

CREATE OR REPLACE FUNCTION auto_generate_codigo_incidente()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.codigo_incidente IS NULL OR NEW.codigo_incidente = '' THEN
        NEW.codigo_incidente := generate_sequential_code('INC-', 'incidentes', 'codigo_incidente');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_auto_codigo_incidente
    BEFORE INSERT ON incidentes
    FOR EACH ROW
    EXECUTE FUNCTION auto_generate_codigo_incidente();

CREATE OR REPLACE FUNCTION auto_generate_codigo_evento()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.codigo_evento IS NULL OR NEW.codigo_evento = '' THEN
        NEW.codigo_evento := generate_sequential_code('EVT-', 'eventos', 'codigo_evento');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_auto_codigo_evento
    BEFORE INSERT ON eventos
    FOR EACH ROW
    EXECUTE FUNCTION auto_generate_codigo_evento();

-- Create function to validate route capacity
CREATE OR REPLACE FUNCTION validate_route_capacity()
RETURNS TRIGGER AS $$
DECLARE
    current_capacity INTEGER;
    max_capacity INTEGER;
    companion_count INTEGER;
BEGIN
    -- Get max capacity from vehicle
    SELECT v.capacidade_total INTO max_capacity
    FROM rotas r
    JOIN veiculos v ON r.veiculo_id = v.id
    WHERE r.id = NEW.rota_id;
    
    -- Count current students in route
    SELECT COUNT(*) INTO current_capacity
    FROM alunos
    WHERE rota_id = NEW.rota_id AND status = 'ATIVO';
    
    -- Count companions
    SELECT COUNT(*) INTO companion_count
    FROM alunos
    WHERE rota_id = NEW.rota_id 
    AND status = 'ATIVO' 
    AND nome_acompanhante IS NOT NULL 
    AND nome_acompanhante != '';
    
    -- Check if adding this student would exceed capacity
    IF (current_capacity + companion_count + 
        CASE WHEN NEW.nome_acompanhante IS NOT NULL AND NEW.nome_acompanhante != '' THEN 2 ELSE 1 END) > max_capacity THEN
        RAISE EXCEPTION 'Capacidade da rota excedida. Máximo: %, Atual: %', max_capacity, current_capacity + companion_count;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_validate_route_capacity
    BEFORE INSERT OR UPDATE ON alunos
    FOR EACH ROW
    EXECUTE FUNCTION validate_route_capacity();

-- Create function to log changes
CREATE OR REPLACE FUNCTION log_data_changes()
RETURNS TRIGGER AS $$
DECLARE
    user_id UUID;
    action_type TEXT;
BEGIN
    -- Get current user from auth context (if available)
    user_id := auth.uid();
    
    -- Determine action type
    IF TG_OP = 'INSERT' THEN
        action_type := 'CREATE';
    ELSIF TG_OP = 'UPDATE' THEN
        action_type := 'UPDATE';
    ELSIF TG_OP = 'DELETE' THEN
        action_type := 'DELETE';
    END IF;
    
    -- Insert log entry
    INSERT INTO logs_sistema (
        usuario_id,
        nivel,
        servico,
        acao,
        mensagem,
        detalhes,
        tabela_afetada,
        registro_id
    ) VALUES (
        user_id,
        'INFO',
        'DATABASE',
        action_type,
        format('%s operation on table %s', action_type, TG_TABLE_NAME),
        CASE 
            WHEN TG_OP = 'DELETE' THEN to_jsonb(OLD)
            ELSE to_jsonb(NEW)
        END,
        TG_TABLE_NAME,
        CASE 
            WHEN TG_OP = 'DELETE' THEN OLD.id
            ELSE NEW.id
        END
    );
    
    RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
END;
$$ LANGUAGE plpgsql;

-- Create audit triggers for important tables
CREATE TRIGGER trigger_log_alunos_changes
    AFTER INSERT OR UPDATE OR DELETE ON alunos
    FOR EACH ROW
    EXECUTE FUNCTION log_data_changes();

CREATE TRIGGER trigger_log_frequencia_changes
    AFTER INSERT OR UPDATE OR DELETE ON frequencia
    FOR EACH ROW
    EXECUTE FUNCTION log_data_changes();

CREATE TRIGGER trigger_log_incidentes_changes
    AFTER INSERT OR UPDATE OR DELETE ON incidentes
    FOR EACH ROW
    EXECUTE FUNCTION log_data_changes();

-- Insert default configurations
INSERT INTO configuracoes_sistema (chave, valor, descricao, tipo_valor) VALUES
('app_name', 'SIG-TE', 'Nome da aplicação', 'string'),
('app_version', '2.0.0', 'Versão da aplicação', 'string'),
('max_students_per_route', '50', 'Máximo de alunos por rota', 'number'),
('backup_retention_days', '30', 'Dias de retenção de backup', 'number'),
('notification_email', 'admin@sig-te.com', 'Email para notificações do sistema', 'string'),
('enable_realtime', 'true', 'Habilitar atualizações em tempo real', 'boolean'),
('enable_geolocation', 'true', 'Habilitar geolocalização na frequência', 'boolean'),
('enable_photo_upload', 'true', 'Habilitar upload de fotos', 'boolean');

-- Create views for common queries
CREATE VIEW view_alunos_completo AS
SELECT 
    a.*,
    r.codigo_rota,
    r.nome_rota,
    r.turno,
    e.nome_escola,
    v.placa as veiculo_placa,
    v.modelo as veiculo_modelo,
    u.nome_completo as monitor_nome
FROM alunos a
JOIN rotas r ON a.rota_id = r.id
JOIN escolas e ON r.escola_id = e.id
JOIN veiculos v ON r.veiculo_id = v.id
JOIN usuarios u ON r.monitor_id = u.id;

CREATE VIEW view_frequencia_completo AS
SELECT 
    f.*,
    a.nome_completo as aluno_nome,
    a.ra_aluno,
    r.codigo_rota,
    r.nome_rota,
    e.nome_escola,
    u.nome_completo as monitor_nome
FROM frequencia f
JOIN alunos a ON f.aluno_id = a.id
JOIN rotas r ON f.rota_id = r.id
JOIN escolas e ON r.escola_id = e.id
JOIN usuarios u ON f.monitor_id = u.id;

CREATE VIEW view_rotas_ocupacao AS
SELECT 
    r.*,
    e.nome_escola,
    v.placa as veiculo_placa,
    v.capacidade_total,
    u.nome_completo as monitor_nome,
    COUNT(a.id) as alunos_cadastrados,
    COUNT(CASE WHEN a.nome_acompanhante IS NOT NULL AND a.nome_acompanhante != '' THEN 1 END) as acompanhantes,
    (COUNT(a.id) + COUNT(CASE WHEN a.nome_acompanhante IS NOT NULL AND a.nome_acompanhante != '' THEN 1 END)) as ocupacao_total,
    ROUND(
        (COUNT(a.id) + COUNT(CASE WHEN a.nome_acompanhante IS NOT NULL AND a.nome_acompanhante != '' THEN 1 END)) * 100.0 / v.capacidade_total, 
        2
    ) as percentual_ocupacao
FROM rotas r
JOIN escolas e ON r.escola_id = e.id
JOIN veiculos v ON r.veiculo_id = v.id
JOIN usuarios u ON r.monitor_id = u.id
LEFT JOIN alunos a ON r.id = a.rota_id AND a.status = 'ATIVO'
GROUP BY r.id, e.nome_escola, v.placa, v.capacidade_total, u.nome_completo;

-- Enable Row Level Security on all tables
ALTER TABLE escolas ENABLE ROW LEVEL SECURITY;
ALTER TABLE usuarios ENABLE ROW LEVEL SECURITY;
ALTER TABLE veiculos ENABLE ROW LEVEL SECURITY;
ALTER TABLE rotas ENABLE ROW LEVEL SECURITY;
ALTER TABLE alunos ENABLE ROW LEVEL SECURITY;
ALTER TABLE frequencia ENABLE ROW LEVEL SECURITY;
ALTER TABLE incidentes ENABLE ROW LEVEL SECURITY;
ALTER TABLE eventos ENABLE ROW LEVEL SECURITY;
ALTER TABLE controle_vagas ENABLE ROW LEVEL SECURITY;
ALTER TABLE logs_sistema ENABLE ROW LEVEL SECURITY;
ALTER TABLE configuracoes_sistema ENABLE ROW LEVEL SECURITY;
ALTER TABLE notificacoes ENABLE ROW LEVEL SECURITY;


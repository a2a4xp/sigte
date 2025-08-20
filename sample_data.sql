-- Sample Data for SIG-TE Supabase
-- This file contains sample data to test the system

-- Insert sample schools
INSERT INTO escolas (id, nome_escola, endereco, telefone, email) VALUES
('550e8400-e29b-41d4-a716-446655440001', 'Escola Municipal João Silva', 'Rua das Flores, 123 - Centro', '(61) 3333-1111', 'joao.silva@edu.gov.br'),
('550e8400-e29b-41d4-a716-446655440002', 'Colégio Estadual Maria Santos', 'Av. Principal, 456 - Jardim América', '(61) 3333-2222', 'maria.santos@edu.gov.br'),
('550e8400-e29b-41d4-a716-446655440003', 'Centro Educacional Dom Pedro', 'Rua da Educação, 789 - Vila Nova', '(61) 3333-3333', 'dom.pedro@edu.gov.br');

-- Insert sample users (monitors and secretaries)
-- Note: In a real scenario, these would be created through Supabase Auth
INSERT INTO usuarios (id, email, celular, nome_completo, tipo_usuario, escola_id, observacoes) VALUES
-- Secretários
('550e8400-e29b-41d4-a716-446655440011', 'ana.secretaria@escola1.com', '61999991111', 'Ana Paula Secretária', 'SECRETARIO', '550e8400-e29b-41d4-a716-446655440001', 'Secretária responsável pela Escola João Silva'),
('550e8400-e29b-41d4-a716-446655440012', 'carlos.secretario@escola2.com', '61999992222', 'Carlos Roberto Secretário', 'SECRETARIO', '550e8400-e29b-41d4-a716-446655440002', 'Secretário responsável pela Escola Maria Santos'),
('550e8400-e29b-41d4-a716-446655440013', 'lucia.admin@escola3.com', '61999993333', 'Lúcia Administradora', 'SECRETARIO', '550e8400-e29b-41d4-a716-446655440003', 'Administradora do Centro Dom Pedro'),

-- Monitores
('550e8400-e29b-41d4-a716-446655440021', 'joao.monitor@transporte.com', '61999994444', 'João Carlos Monitor', 'MONITOR', '550e8400-e29b-41d4-a716-446655440001', 'Monitor experiente, 5 anos de serviço'),
('550e8400-e29b-41d4-a716-446655440022', 'maria.monitora@transporte.com', '61999995555', 'Maria José Monitora', 'MONITOR', '550e8400-e29b-41d4-a716-446655440001', 'Monitora especializada em crianças especiais'),
('550e8400-e29b-41d4-a716-446655440023', 'pedro.monitor@transporte.com', '61999996666', 'Pedro Silva Monitor', 'MONITOR', '550e8400-e29b-41d4-a716-446655440002', 'Monitor responsável por rotas matutinas'),
('550e8400-e29b-41d4-a716-446655440024', 'fernanda.monitora@transporte.com', '61999997777', 'Fernanda Costa Monitora', 'MONITOR', '550e8400-e29b-41d4-a716-446655440002', 'Monitora vespertina'),
('550e8400-e29b-41d4-a716-446655440025', 'roberto.monitor@transporte.com', '61999998888', 'Roberto Santos Monitor', 'MONITOR', '550e8400-e29b-41d4-a716-446655440003', 'Monitor noturno');

-- Insert sample vehicles
INSERT INTO veiculos (id, codigo_veiculo, placa, modelo, capacidade_total, ano_fabricacao, cor, observacoes) VALUES
('550e8400-e29b-41d4-a716-446655440031', 'VEI-0001', 'ABC1D23', 'Mercedes-Benz OF-1721', 44, 2020, 'Amarelo', 'Ônibus escolar padrão com ar condicionado'),
('550e8400-e29b-41d4-a716-446655440032', 'VEI-0002', 'DEF4E56', 'Volkswagen 17.230 EOD', 40, 2019, 'Amarelo', 'Ônibus com acessibilidade para cadeirantes'),
('550e8400-e29b-41d4-a716-446655440033', 'VEI-0003', 'GHI7F89', 'Iveco Daily 70C17', 28, 2021, 'Amarelo', 'Micro-ônibus para rotas menores'),
('550e8400-e29b-41d4-a716-446655440034', 'VEI-0004', 'JKL0G12', 'Mercedes-Benz Sprinter', 20, 2022, 'Branco', 'Van escolar para grupos pequenos'),
('550e8400-e29b-41d4-a716-446655440035', 'VEI-0005', 'MNO3H45', 'Volkswagen 9.160 OD', 35, 2020, 'Amarelo', 'Ônibus médio com GPS integrado');

-- Insert sample routes
INSERT INTO rotas (id, codigo_rota, nome_rota, escola_id, veiculo_id, monitor_id, turno, itinerario_padrao, dias_semana, vagas_totais, observacoes) VALUES
('550e8400-e29b-41d4-a716-446655440041', 'RT-001-M', 'Rota Centro Manhã', '550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440031', '550e8400-e29b-41d4-a716-446655440021', 'MANHA', 'Centro → Escola João Silva', '{1,2,3,4,5}', 44, 'Rota principal do centro da cidade'),
('550e8400-e29b-41d4-a716-446655440042', 'RT-002-M', 'Rota Jardim Manhã', '550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440033', '550e8400-e29b-41d4-a716-446655440022', 'MANHA', 'Jardim América → Escola João Silva', '{1,2,3,4,5}', 28, 'Rota para bairro Jardim América'),
('550e8400-e29b-41d4-a716-446655440043', 'RT-003-T', 'Rota Principal Tarde', '550e8400-e29b-41d4-a716-446655440002', '550e8400-e29b-41d4-a716-446655440032', '550e8400-e29b-41d4-a716-446655440023', 'TARDE', 'Vila Nova → Escola Maria Santos', '{1,2,3,4,5}', 40, 'Rota vespertina com acessibilidade'),
('550e8400-e29b-41d4-a716-446655440044', 'RT-004-T', 'Rota Residencial Tarde', '550e8400-e29b-41d4-a716-446655440002', '550e8400-e29b-41d4-a716-446655440034', '550e8400-e29b-41d4-a716-446655440024', 'TARDE', 'Setor Residencial → Escola Maria Santos', '{1,2,3,4,5}', 20, 'Van para área residencial'),
('550e8400-e29b-41d4-a716-446655440045', 'RT-005-N', 'Rota Noturna EJA', '550e8400-e29b-41d4-a716-446655440003', '550e8400-e29b-41d4-a716-446655440035', '550e8400-e29b-41d4-a716-446655440025', 'NOITE', 'Diversos bairros → Centro Dom Pedro', '{1,2,3,4,5}', 35, 'Rota para Educação de Jovens e Adultos');

-- Insert sample students
INSERT INTO alunos (id, codigo_aluno, nome_completo, cpf, ra_aluno, rota_id, endereco, nome_acompanhante, celular_responsavel, contato_emergencia_nome, contato_emergencia_telefone, data_nascimento) VALUES
-- Alunos da Rota Centro Manhã
('550e8400-e29b-41d4-a716-446655440051', 'ALU-0001', 'Ana Beatriz Silva', '12345678901', 'RA001', '550e8400-e29b-41d4-a716-446655440041', 'Rua A, 100 - Centro', 'Maria Silva', '61988881111', 'José Silva', '61977771111', '2010-03-15'),
('550e8400-e29b-41d4-a716-446655440052', 'ALU-0002', 'Bruno Carlos Santos', '23456789012', 'RA002', '550e8400-e29b-41d4-a716-446655440041', 'Rua B, 200 - Centro', NULL, '61988882222', 'Ana Santos', '61977772222', '2009-07-22'),
('550e8400-e29b-41d4-a716-446655440053', 'ALU-0003', 'Carla Dias Oliveira', '34567890123', 'RA003', '550e8400-e29b-41d4-a716-446655440041', 'Rua C, 300 - Centro', 'Pedro Oliveira', '61988883333', 'Lucia Oliveira', '61977773333', '2011-01-10'),

-- Alunos da Rota Jardim Manhã
('550e8400-e29b-41d4-a716-446655440054', 'ALU-0004', 'Daniel Eduardo Costa', '45678901234', 'RA004', '550e8400-e29b-41d4-a716-446655440042', 'Rua D, 400 - Jardim América', NULL, '61988884444', 'Roberto Costa', '61977774444', '2010-11-05'),
('550e8400-e29b-41d4-a716-446655440055', 'ALU-0005', 'Eduarda Fernandes Lima', '56789012345', 'RA005', '550e8400-e29b-41d4-a716-446655440042', 'Rua E, 500 - Jardim América', 'Carlos Lima', '61988885555', 'Fernanda Lima', '61977775555', '2009-09-18'),

-- Alunos da Rota Principal Tarde
('550e8400-e29b-41d4-a716-446655440056', 'ALU-0006', 'Felipe Gabriel Rocha', '67890123456', 'RA006', '550e8400-e29b-41d4-a716-446655440043', 'Rua F, 600 - Vila Nova', NULL, '61988886666', 'Marcos Rocha', '61977776666', '2008-12-03'),
('550e8400-e29b-41d4-a716-446655440057', 'ALU-0007', 'Gabriela Helena Souza', '78901234567', 'RA007', '550e8400-e29b-41d4-a716-446655440043', 'Rua G, 700 - Vila Nova', 'Helena Souza', '61988887777', 'João Souza', '61977777777', '2010-04-27'),

-- Alunos da Rota Residencial Tarde
('550e8400-e29b-41d4-a716-446655440058', 'ALU-0008', 'Henrique Igor Alves', '89012345678', 'RA008', '550e8400-e29b-41d4-a716-446655440044', 'Rua H, 800 - Setor Residencial', NULL, '61988888888', 'Igor Alves', '61977778888', '2009-06-14'),
('550e8400-e29b-41d4-a716-446655440059', 'ALU-0009', 'Isabela Júlia Martins', '90123456789', 'RA009', '550e8400-e29b-41d4-a716-446655440044', 'Rua I, 900 - Setor Residencial', 'Júlia Martins', '61988889999', 'Paulo Martins', '61977779999', '2011-08-09'),

-- Alunos da Rota Noturna EJA
('550e8400-e29b-41d4-a716-446655440060', 'ALU-0010', 'João Lucas Pereira', '01234567890', 'RA010', '550e8400-e29b-41d4-a716-446655440045', 'Rua J, 1000 - Diversos', NULL, '61988880000', 'Lucas Pereira', '61977770000', '1995-02-20'),
('550e8400-e29b-41d4-a716-446655440061', 'ALU-0011', 'Larissa Maria Barbosa', '11234567890', 'RA011', '550e8400-e29b-41d4-a716-446655440045', 'Rua L, 1100 - Diversos', NULL, '61988881010', 'Maria Barbosa', '61977771010', '1998-10-12');

-- Insert sample attendance records (last 7 days)
INSERT INTO frequencia (aluno_id, rota_id, monitor_id, data_frequencia, tipo_viagem, status_frequencia, observacoes) VALUES
-- Frequência de hoje
('550e8400-e29b-41d4-a716-446655440051', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE, 'IDA', 'PRESENTE', 'Aluno embarcou normalmente'),
('550e8400-e29b-41d4-a716-446655440051', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE, 'VOLTA', 'PRESENTE', 'Aluno desembarcou normalmente'),
('550e8400-e29b-41d4-a716-446655440052', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE, 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440052', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE, 'VOLTA', 'AUSENTE', 'Responsável buscou na escola'),
('550e8400-e29b-41d4-a716-446655440053', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE, 'IDA', 'AUSENTE', 'Faltou à aula'),

-- Frequência de ontem
('550e8400-e29b-41d4-a716-446655440051', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440051', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'VOLTA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440052', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440052', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'VOLTA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440053', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440053', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440021', CURRENT_DATE - INTERVAL '1 day', 'VOLTA', 'PRESENTE', NULL),

-- Frequência de outros alunos e rotas
('550e8400-e29b-41d4-a716-446655440054', '550e8400-e29b-41d4-a716-446655440042', '550e8400-e29b-41d4-a716-446655440022', CURRENT_DATE, 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440054', '550e8400-e29b-41d4-a716-446655440042', '550e8400-e29b-41d4-a716-446655440022', CURRENT_DATE, 'VOLTA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440055', '550e8400-e29b-41d4-a716-446655440042', '550e8400-e29b-41d4-a716-446655440022', CURRENT_DATE, 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440055', '550e8400-e29b-41d4-a716-446655440042', '550e8400-e29b-41d4-a716-446655440022', CURRENT_DATE, 'VOLTA', 'AUSENTE', 'Saiu mais cedo da escola'),

('550e8400-e29b-41d4-a716-446655440056', '550e8400-e29b-41d4-a716-446655440043', '550e8400-e29b-41d4-a716-446655440023', CURRENT_DATE, 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440056', '550e8400-e29b-41d4-a716-446655440043', '550e8400-e29b-41d4-a716-446655440023', CURRENT_DATE, 'VOLTA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440057', '550e8400-e29b-41d4-a716-446655440043', '550e8400-e29b-41d4-a716-446655440023', CURRENT_DATE, 'IDA', 'PRESENTE', NULL),
('550e8400-e29b-41d4-a716-446655440057', '550e8400-e29b-41d4-a716-446655440043', '550e8400-e29b-41d4-a716-446655440023', CURRENT_DATE, 'VOLTA', 'PRESENTE', NULL);

-- Insert sample incidents
INSERT INTO incidentes (codigo_incidente, data_incidente, tipo_incidente, titulo, descricao, rota_id, veiculo_id, monitor_id, gravidade) VALUES
('INC-0001', CURRENT_DATE - INTERVAL '2 days', 'ATRASO', 'Atraso por trânsito intenso', 'Rota atrasou 15 minutos devido ao trânsito intenso na Av. Principal durante horário de pico', '550e8400-e29b-41d4-a716-446655440041', '550e8400-e29b-41d4-a716-446655440031', '550e8400-e29b-41d4-a716-446655440021', 2),
('INC-0002', CURRENT_DATE - INTERVAL '5 days', 'PROBLEMA_MECANICO', 'Pneu furado', 'Veículo teve pneu furado na Rua das Flores. Foi necessário trocar o pneu, causando atraso de 30 minutos', '550e8400-e29b-41d4-a716-446655440042', '550e8400-e29b-41d4-a716-446655440033', '550e8400-e29b-41d4-a716-446655440022', 3),
('INC-0003', CURRENT_DATE - INTERVAL '1 week', 'COMPORTAMENTAL', 'Discussão entre alunos', 'Dois alunos tiveram uma discussão durante o trajeto. Monitor interveio e situação foi resolvida', '550e8400-e29b-41d4-a716-446655440043', '550e8400-e29b-41d4-a716-446655440032', '550e8400-e29b-41d4-a716-446655440023', 1);

-- Insert sample events
INSERT INTO eventos (codigo_evento, escola_id, secretario_id, tipo_evento, titulo, descricao, data_evento, hora_inicio, hora_fim) VALUES
('EVT-0001', '550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440011', 'PONTO_FACULTATIVO', 'Dia do Servidor Público', 'Ponto facultativo em comemoração ao Dia do Servidor Público', CURRENT_DATE + INTERVAL '1 week', '08:00', '17:00'),
('EVT-0002', '550e8400-e29b-41d4-a716-446655440002', '550e8400-e29b-41d4-a716-446655440012', 'REPOSICAO', 'Reposição de aulas perdidas', 'Reposição das aulas perdidas devido ao feriado prolongado', CURRENT_DATE + INTERVAL '2 weeks', '07:30', '11:30'),
('EVT-0003', '550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440011', 'ATIVIDADE_EXTRACURRICULAR', 'Visita ao Museu Nacional', 'Atividade educativa no Museu Nacional de Brasília', CURRENT_DATE + INTERVAL '3 weeks', '08:00', '16:00');

-- Insert sample capacity control
INSERT INTO controle_vagas (rota_id, data_controle, vagas_ocupadas, vagas_disponiveis, alunos_presentes) VALUES
('550e8400-e29b-41d4-a716-446655440041', CURRENT_DATE, 3, 41, ARRAY['550e8400-e29b-41d4-a716-446655440051', '550e8400-e29b-41d4-a716-446655440052']),
('550e8400-e29b-41d4-a716-446655440042', CURRENT_DATE, 2, 26, ARRAY['550e8400-e29b-41d4-a716-446655440054', '550e8400-e29b-41d4-a716-446655440055']),
('550e8400-e29b-41d4-a716-446655440043', CURRENT_DATE, 2, 38, ARRAY['550e8400-e29b-41d4-a716-446655440056', '550e8400-e29b-41d4-a716-446655440057']),
('550e8400-e29b-41d4-a716-446655440044', CURRENT_DATE, 2, 18, ARRAY['550e8400-e29b-41d4-a716-446655440058', '550e8400-e29b-41d4-a716-446655440059']),
('550e8400-e29b-41d4-a716-446655440045', CURRENT_DATE, 2, 33, ARRAY['550e8400-e29b-41d4-a716-446655440060', '550e8400-e29b-41d4-a716-446655440061']);

-- Insert sample system logs
INSERT INTO logs_sistema (usuario_id, nivel, servico, acao, mensagem, detalhes) VALUES
('550e8400-e29b-41d4-a716-446655440021', 'INFO', 'FREQUENCIA', 'CREATE', 'Frequência registrada com sucesso', '{"aluno_id": "550e8400-e29b-41d4-a716-446655440051", "status": "PRESENTE"}'),
('550e8400-e29b-41d4-a716-446655440011', 'INFO', 'ALUNOS', 'CREATE', 'Novo aluno cadastrado', '{"aluno_nome": "Ana Beatriz Silva", "rota": "RT-001-M"}'),
('550e8400-e29b-41d4-a716-446655440022', 'WARN', 'INCIDENTES', 'CREATE', 'Incidente reportado', '{"tipo": "PROBLEMA_MECANICO", "gravidade": 3}'),
('550e8400-e29b-41d4-a716-446655440012', 'INFO', 'EVENTOS', 'CREATE', 'Evento agendado', '{"tipo": "REPOSICAO", "data": "2025-01-15"}');

-- Insert sample notifications
INSERT INTO notificacoes (usuario_id, titulo, mensagem, tipo, lida) VALUES
('550e8400-e29b-41d4-a716-446655440021', 'Novo aluno na rota', 'Um novo aluno foi adicionado à sua rota RT-001-M', 'ALUNO_ADICIONADO', false),
('550e8400-e29b-41d4-a716-446655440011', 'Incidente reportado', 'Um incidente foi reportado na rota RT-002-M', 'INCIDENTE', false),
('550e8400-e29b-41d4-a716-446655440023', 'Evento agendado', 'Novo evento agendado para sua escola', 'EVENTO', true),
('550e8400-e29b-41d4-a716-446655440022', 'Capacidade da rota', 'A rota RT-002-M está próxima da capacidade máxima', 'CAPACIDADE', false);

-- Create some additional frequency records for better analytics
DO $$
DECLARE
    i INTEGER;
    student_ids UUID[] := ARRAY[
        '550e8400-e29b-41d4-a716-446655440051',
        '550e8400-e29b-41d4-a716-446655440052',
        '550e8400-e29b-41d4-a716-446655440053',
        '550e8400-e29b-41d4-a716-446655440054',
        '550e8400-e29b-41d4-a716-446655440055'
    ];
    route_ids UUID[] := ARRAY[
        '550e8400-e29b-41d4-a716-446655440041',
        '550e8400-e29b-41d4-a716-446655440041',
        '550e8400-e29b-41d4-a716-446655440041',
        '550e8400-e29b-41d4-a716-446655440042',
        '550e8400-e29b-41d4-a716-446655440042'
    ];
    monitor_ids UUID[] := ARRAY[
        '550e8400-e29b-41d4-a716-446655440021',
        '550e8400-e29b-41d4-a716-446655440021',
        '550e8400-e29b-41d4-a716-446655440021',
        '550e8400-e29b-41d4-a716-446655440022',
        '550e8400-e29b-41d4-a716-446655440022'
    ];
    current_date_iter DATE;
    attendance_status attendance_status;
BEGIN
    -- Generate attendance for the last 30 days
    FOR i IN 1..30 LOOP
        current_date_iter := CURRENT_DATE - INTERVAL '1 day' * i;
        
        -- Skip weekends (Saturday = 6, Sunday = 0)
        IF EXTRACT(DOW FROM current_date_iter) NOT IN (0, 6) THEN
            FOR j IN 1..array_length(student_ids, 1) LOOP
                -- Random attendance (90% present, 10% absent)
                attendance_status := CASE WHEN random() < 0.9 THEN 'PRESENTE' ELSE 'AUSENTE' END;
                
                -- Insert IDA
                INSERT INTO frequencia (aluno_id, rota_id, monitor_id, data_frequencia, tipo_viagem, status_frequencia)
                VALUES (student_ids[j], route_ids[j], monitor_ids[j], current_date_iter, 'IDA', attendance_status);
                
                -- Insert VOLTA (only if present in IDA)
                IF attendance_status = 'PRESENTE' THEN
                    attendance_status := CASE WHEN random() < 0.95 THEN 'PRESENTE' ELSE 'AUSENTE' END;
                    INSERT INTO frequencia (aluno_id, rota_id, monitor_id, data_frequencia, tipo_viagem, status_frequencia)
                    VALUES (student_ids[j], route_ids[j], monitor_ids[j], current_date_iter, 'VOLTA', attendance_status);
                END IF;
            END LOOP;
        END IF;
    END LOOP;
END $$;

-- Update route capacity based on actual students
UPDATE rotas SET vagas_totais = (
    SELECT COUNT(*) + 5 -- Add some buffer
    FROM alunos 
    WHERE alunos.rota_id = rotas.id 
    AND alunos.status = 'ATIVO'
);

-- Create some test data for analytics
INSERT INTO logs_sistema (nivel, servico, acao, mensagem, detalhes) VALUES
('INFO', 'SISTEMA', 'STARTUP', 'Sistema inicializado com dados de exemplo', '{"version": "2.0.0", "environment": "development"}'),
('INFO', 'DATABASE', 'MIGRATION', 'Dados de exemplo inseridos com sucesso', '{"tables_populated": 12, "total_records": 100}');

-- Verify data integrity
DO $$
DECLARE
    escola_count INTEGER;
    usuario_count INTEGER;
    aluno_count INTEGER;
    frequencia_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO escola_count FROM escolas;
    SELECT COUNT(*) INTO usuario_count FROM usuarios;
    SELECT COUNT(*) INTO aluno_count FROM alunos;
    SELECT COUNT(*) INTO frequencia_count FROM frequencia;
    
    RAISE NOTICE 'Dados inseridos com sucesso:';
    RAISE NOTICE 'Escolas: %', escola_count;
    RAISE NOTICE 'Usuários: %', usuario_count;
    RAISE NOTICE 'Alunos: %', aluno_count;
    RAISE NOTICE 'Registros de frequência: %', frequencia_count;
    
    IF escola_count = 0 OR usuario_count = 0 OR aluno_count = 0 THEN
        RAISE EXCEPTION 'Erro na inserção de dados de exemplo';
    END IF;
END $$;


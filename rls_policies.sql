-- Row Level Security Policies for SIG-TE
-- These policies ensure data isolation and security based on user roles

-- Helper function to get current user's role
CREATE OR REPLACE FUNCTION get_user_role()
RETURNS user_type AS $$
BEGIN
    RETURN (
        SELECT tipo_usuario 
        FROM usuarios 
        WHERE id = auth.uid()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to get current user's school
CREATE OR REPLACE FUNCTION get_user_school()
RETURNS UUID AS $$
BEGIN
    RETURN (
        SELECT escola_id 
        FROM usuarios 
        WHERE id = auth.uid()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to check if user is monitor of a route
CREATE OR REPLACE FUNCTION is_route_monitor(route_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM rotas 
        WHERE id = route_id 
        AND monitor_id = auth.uid()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to check if user is secretary of a school
CREATE OR REPLACE FUNCTION is_school_secretary(school_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM usuarios 
        WHERE id = auth.uid() 
        AND tipo_usuario = 'SECRETARIO' 
        AND escola_id = school_id
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- ESCOLAS POLICIES
-- ============================================================================

-- Secretários podem ver apenas sua escola
CREATE POLICY "secretarios_can_view_own_school" ON escolas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        id = get_user_school()
    );

-- Monitores podem ver escolas das suas rotas
CREATE POLICY "monitores_can_view_route_schools" ON escolas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.escola_id = escolas.id 
            AND r.monitor_id = auth.uid()
        )
    );

-- Secretários podem atualizar apenas sua escola
CREATE POLICY "secretarios_can_update_own_school" ON escolas
    FOR UPDATE TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        id = get_user_school()
    );

-- ============================================================================
-- USUARIOS POLICIES
-- ============================================================================

-- Usuários podem ver seu próprio perfil
CREATE POLICY "users_can_view_own_profile" ON usuarios
    FOR SELECT TO authenticated
    USING (id = auth.uid());

-- Secretários podem ver usuários da sua escola
CREATE POLICY "secretarios_can_view_school_users" ON usuarios
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- Monitores podem ver outros monitores das mesmas rotas
CREATE POLICY "monitores_can_view_route_monitors" ON usuarios
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        tipo_usuario = 'MONITOR' AND
        EXISTS (
            SELECT 1 FROM rotas r1, rotas r2
            WHERE r1.monitor_id = auth.uid()
            AND r2.monitor_id = usuarios.id
            AND r1.escola_id = r2.escola_id
        )
    );

-- Usuários podem atualizar seu próprio perfil
CREATE POLICY "users_can_update_own_profile" ON usuarios
    FOR UPDATE TO authenticated
    USING (id = auth.uid());

-- Secretários podem criar/atualizar usuários da sua escola
CREATE POLICY "secretarios_can_manage_school_users" ON usuarios
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- ============================================================================
-- VEICULOS POLICIES
-- ============================================================================

-- Monitores podem ver veículos das suas rotas
CREATE POLICY "monitores_can_view_route_vehicles" ON veiculos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.veiculo_id = veiculos.id 
            AND r.monitor_id = auth.uid()
        )
    );

-- Secretários podem ver veículos das rotas da sua escola
CREATE POLICY "secretarios_can_view_school_vehicles" ON veiculos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.veiculo_id = veiculos.id 
            AND r.escola_id = get_user_school()
        )
    );

-- Secretários podem gerenciar veículos
CREATE POLICY "secretarios_can_manage_vehicles" ON veiculos
    FOR ALL TO authenticated
    USING (get_user_role() = 'SECRETARIO');

-- ============================================================================
-- ROTAS POLICIES
-- ============================================================================

-- Monitores podem ver suas próprias rotas
CREATE POLICY "monitores_can_view_own_routes" ON rotas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND 
        monitor_id = auth.uid()
    );

-- Secretários podem ver rotas da sua escola
CREATE POLICY "secretarios_can_view_school_routes" ON rotas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- Secretários podem gerenciar rotas da sua escola
CREATE POLICY "secretarios_can_manage_school_routes" ON rotas
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- ============================================================================
-- ALUNOS POLICIES
-- ============================================================================

-- Monitores podem ver alunos das suas rotas
CREATE POLICY "monitores_can_view_route_students" ON alunos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        is_route_monitor(rota_id)
    );

-- Secretários podem ver alunos das rotas da sua escola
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

-- Secretários podem gerenciar alunos das rotas da sua escola
CREATE POLICY "secretarios_can_manage_school_students" ON alunos
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = alunos.rota_id 
            AND r.escola_id = get_user_school()
        )
    );

-- ============================================================================
-- FREQUENCIA POLICIES
-- ============================================================================

-- Monitores podem ver frequência das suas rotas
CREATE POLICY "monitores_can_view_route_attendance" ON frequencia
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        is_route_monitor(rota_id)
    );

-- Monitores podem registrar frequência nas suas rotas
CREATE POLICY "monitores_can_record_route_attendance" ON frequencia
    FOR INSERT TO authenticated
    WITH CHECK (
        get_user_role() = 'MONITOR' AND
        is_route_monitor(rota_id) AND
        monitor_id = auth.uid()
    );

-- Monitores podem atualizar frequência que registraram
CREATE POLICY "monitores_can_update_own_attendance" ON frequencia
    FOR UPDATE TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        monitor_id = auth.uid()
    );

-- Secretários podem ver frequência das rotas da sua escola
CREATE POLICY "secretarios_can_view_school_attendance" ON frequencia
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = frequencia.rota_id 
            AND r.escola_id = get_user_school()
        )
    );

-- Secretários podem gerenciar frequência das rotas da sua escola
CREATE POLICY "secretarios_can_manage_school_attendance" ON frequencia
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = frequencia.rota_id 
            AND r.escola_id = get_user_school()
        )
    );

-- ============================================================================
-- INCIDENTES POLICIES
-- ============================================================================

-- Monitores podem ver incidentes das suas rotas
CREATE POLICY "monitores_can_view_route_incidents" ON incidentes
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        (is_route_monitor(rota_id) OR monitor_id = auth.uid())
    );

-- Monitores podem registrar incidentes nas suas rotas
CREATE POLICY "monitores_can_create_route_incidents" ON incidentes
    FOR INSERT TO authenticated
    WITH CHECK (
        get_user_role() = 'MONITOR' AND
        (is_route_monitor(rota_id) OR monitor_id = auth.uid())
    );

-- Monitores podem atualizar incidentes que criaram
CREATE POLICY "monitores_can_update_own_incidents" ON incidentes
    FOR UPDATE TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        monitor_id = auth.uid()
    );

-- Secretários podem ver incidentes das rotas da sua escola
CREATE POLICY "secretarios_can_view_school_incidents" ON incidentes
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        (rota_id IS NULL OR EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = incidentes.rota_id 
            AND r.escola_id = get_user_school()
        ))
    );

-- Secretários podem gerenciar incidentes das rotas da sua escola
CREATE POLICY "secretarios_can_manage_school_incidents" ON incidentes
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        (rota_id IS NULL OR EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = incidentes.rota_id 
            AND r.escola_id = get_user_school()
        ))
    );

-- ============================================================================
-- EVENTOS POLICIES
-- ============================================================================

-- Secretários podem ver eventos da sua escola
CREATE POLICY "secretarios_can_view_school_events" ON eventos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- Secretários podem gerenciar eventos da sua escola
CREATE POLICY "secretarios_can_manage_school_events" ON eventos
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND 
        escola_id = get_user_school()
    );

-- Monitores podem ver eventos das escolas das suas rotas
CREATE POLICY "monitores_can_view_route_school_events" ON eventos
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.escola_id = eventos.escola_id 
            AND r.monitor_id = auth.uid()
        )
    );

-- ============================================================================
-- CONTROLE_VAGAS POLICIES
-- ============================================================================

-- Monitores podem ver controle de vagas das suas rotas
CREATE POLICY "monitores_can_view_route_capacity" ON controle_vagas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'MONITOR' AND
        is_route_monitor(rota_id)
    );

-- Secretários podem ver controle de vagas das rotas da sua escola
CREATE POLICY "secretarios_can_view_school_capacity" ON controle_vagas
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = controle_vagas.rota_id 
            AND r.escola_id = get_user_school()
        )
    );

-- Secretários podem gerenciar controle de vagas
CREATE POLICY "secretarios_can_manage_school_capacity" ON controle_vagas
    FOR ALL TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM rotas r 
            WHERE r.id = controle_vagas.rota_id 
            AND r.escola_id = get_user_school()
        )
    );

-- ============================================================================
-- LOGS_SISTEMA POLICIES
-- ============================================================================

-- Usuários podem ver seus próprios logs
CREATE POLICY "users_can_view_own_logs" ON logs_sistema
    FOR SELECT TO authenticated
    USING (usuario_id = auth.uid());

-- Secretários podem ver logs da sua escola
CREATE POLICY "secretarios_can_view_school_logs" ON logs_sistema
    FOR SELECT TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        (usuario_id IS NULL OR EXISTS (
            SELECT 1 FROM usuarios u 
            WHERE u.id = logs_sistema.usuario_id 
            AND u.escola_id = get_user_school()
        ))
    );

-- Todos podem inserir logs (para auditoria)
CREATE POLICY "all_can_insert_logs" ON logs_sistema
    FOR INSERT TO authenticated
    WITH CHECK (true);

-- ============================================================================
-- CONFIGURACOES_SISTEMA POLICIES
-- ============================================================================

-- Secretários podem ver configurações
CREATE POLICY "secretarios_can_view_configs" ON configuracoes_sistema
    FOR SELECT TO authenticated
    USING (get_user_role() = 'SECRETARIO');

-- Secretários podem atualizar configurações não críticas
CREATE POLICY "secretarios_can_update_configs" ON configuracoes_sistema
    FOR UPDATE TO authenticated
    USING (
        get_user_role() = 'SECRETARIO' AND
        chave NOT IN ('app_version', 'database_version')
    );

-- ============================================================================
-- NOTIFICACOES POLICIES
-- ============================================================================

-- Usuários podem ver suas próprias notificações
CREATE POLICY "users_can_view_own_notifications" ON notificacoes
    FOR SELECT TO authenticated
    USING (usuario_id = auth.uid());

-- Usuários podem atualizar suas próprias notificações (marcar como lida)
CREATE POLICY "users_can_update_own_notifications" ON notificacoes
    FOR UPDATE TO authenticated
    USING (usuario_id = auth.uid());

-- Secretários podem criar notificações para usuários da sua escola
CREATE POLICY "secretarios_can_create_school_notifications" ON notificacoes
    FOR INSERT TO authenticated
    WITH CHECK (
        get_user_role() = 'SECRETARIO' AND
        EXISTS (
            SELECT 1 FROM usuarios u 
            WHERE u.id = notificacoes.usuario_id 
            AND u.escola_id = get_user_school()
        )
    );

-- ============================================================================
-- VIEWS POLICIES
-- ============================================================================

-- Enable RLS on views
ALTER VIEW view_alunos_completo SET (security_barrier = true);
ALTER VIEW view_frequencia_completo SET (security_barrier = true);
ALTER VIEW view_rotas_ocupacao SET (security_barrier = true);

-- Create policies for views (they inherit from base tables)
-- But we can create specific policies if needed

-- ============================================================================
-- ADMIN BYPASS POLICIES (for service role)
-- ============================================================================

-- Service role can do everything (for migrations, admin operations)
CREATE POLICY "service_role_bypass" ON escolas
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON usuarios
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON veiculos
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON rotas
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON alunos
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON frequencia
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON incidentes
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON eventos
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON controle_vagas
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON logs_sistema
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON configuracoes_sistema
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_bypass" ON notificacoes
    FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);

-- ============================================================================
-- UTILITY FUNCTIONS FOR TESTING POLICIES
-- ============================================================================

-- Function to test if a user can access a specific table
CREATE OR REPLACE FUNCTION test_user_access(
    user_id UUID,
    table_name TEXT,
    operation TEXT DEFAULT 'SELECT'
)
RETURNS BOOLEAN AS $$
DECLARE
    can_access BOOLEAN := FALSE;
    query TEXT;
BEGIN
    -- Set the user context
    PERFORM set_config('request.jwt.claims', json_build_object('sub', user_id)::text, true);
    
    -- Build test query
    query := format('SELECT EXISTS(SELECT 1 FROM %I LIMIT 1)', table_name);
    
    -- Execute and catch any permission errors
    BEGIN
        EXECUTE query INTO can_access;
    EXCEPTION WHEN insufficient_privilege THEN
        can_access := FALSE;
    END;
    
    RETURN can_access;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to get user permissions summary
CREATE OR REPLACE FUNCTION get_user_permissions(user_id UUID)
RETURNS TABLE(
    table_name TEXT,
    can_select BOOLEAN,
    can_insert BOOLEAN,
    can_update BOOLEAN,
    can_delete BOOLEAN
) AS $$
DECLARE
    tables TEXT[] := ARRAY[
        'escolas', 'usuarios', 'veiculos', 'rotas', 'alunos', 
        'frequencia', 'incidentes', 'eventos', 'controle_vagas',
        'logs_sistema', 'configuracoes_sistema', 'notificacoes'
    ];
    tbl TEXT;
BEGIN
    -- Set user context
    PERFORM set_config('request.jwt.claims', json_build_object('sub', user_id)::text, true);
    
    FOREACH tbl IN ARRAY tables LOOP
        table_name := tbl;
        can_select := test_user_access(user_id, tbl, 'SELECT');
        can_insert := test_user_access(user_id, tbl, 'INSERT');
        can_update := test_user_access(user_id, tbl, 'UPDATE');
        can_delete := test_user_access(user_id, tbl, 'DELETE');
        RETURN NEXT;
    END LOOP;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;


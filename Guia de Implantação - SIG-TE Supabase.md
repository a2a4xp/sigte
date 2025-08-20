# Guia de Implantação - SIG-TE Supabase

## Visão Geral

Este guia fornece instruções detalhadas para implantar o Sistema Integrado de Gestão de Transporte Escolar (SIG-TE) usando Supabase como backend.

## Pré-requisitos

### Software Necessário
- Node.js 18+ e npm/pnpm
- Python 3.11+
- Git
- Conta no Supabase (https://supabase.com)

### Conhecimentos Técnicos
- Básico de SQL e PostgreSQL
- Conceitos de APIs REST
- Configuração de variáveis de ambiente

## Configuração do Supabase

### 1. Criar Projeto no Supabase

1. Acesse https://supabase.com e faça login
2. Clique em "New Project"
3. Escolha sua organização
4. Defina um nome para o projeto (ex: "sig-te-production")
5. Defina uma senha forte para o banco de dados
6. Escolha a região mais próxima
7. Clique em "Create new project"

### 2. Configurar o Banco de Dados

1. Aguarde a criação do projeto (pode levar alguns minutos)
2. Acesse a aba "SQL Editor"
3. Execute o script `database_schema.sql` localizado na raiz do projeto
4. Execute o script `rls_policies.sql` para configurar as políticas de segurança
5. Opcionalmente, execute `sample_data.sql` para dados de teste

### 3. Configurar Autenticação

1. Acesse a aba "Authentication"
2. Em "Settings", configure:
   - Site URL: URL do seu frontend em produção
   - Redirect URLs: URLs permitidas para redirecionamento após login
3. Em "Providers", habilite "Email" se não estiver habilitado
4. Configure outros provedores se necessário (Google, GitHub, etc.)

### 4. Obter Credenciais

1. Acesse "Settings" > "API"
2. Anote as seguintes informações:
   - Project URL
   - Project API keys (anon/public e service_role)

## Configuração do Backend

### 1. Preparar Ambiente

```bash
cd sig-te-backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Configurar Variáveis de Ambiente

Crie o arquivo `.env` na pasta `sig-te-backend`:

```env
# Supabase Configuration
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua_chave_anon_aqui
SUPABASE_SERVICE_KEY=sua_chave_service_role_aqui

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=sua_chave_secreta_muito_forte_aqui

# CORS Configuration
CORS_ORIGINS=https://seu-dominio.com

# Logging Configuration
LOG_LEVEL=INFO
```

### 3. Testar Backend Localmente

```bash
python src/main.py
```

Acesse http://localhost:5000/api/health para verificar se está funcionando.

## Configuração do Frontend

### 1. Preparar Ambiente

```bash
cd sig-te-frontend
pnpm install
```

### 2. Configurar Variáveis de Ambiente

Crie o arquivo `.env` na pasta `sig-te-frontend`:

```env
# Supabase Configuration
VITE_SUPABASE_URL=https://seu-projeto.supabase.co
VITE_SUPABASE_ANON_KEY=sua_chave_anon_aqui

# API Configuration
VITE_API_URL=https://sua-api.com/api

# App Configuration
VITE_APP_NAME=SIG-TE
VITE_APP_VERSION=2.0.0
```

### 3. Testar Frontend Localmente

```bash
pnpm run dev
```

Acesse http://localhost:5173 para verificar se está funcionando.

## Implantação em Produção

### Opção 1: Vercel (Recomendado para Frontend)

1. Instale a CLI do Vercel: `npm i -g vercel`
2. Na pasta do frontend: `vercel`
3. Siga as instruções para conectar ao seu projeto
4. Configure as variáveis de ambiente no dashboard do Vercel

### Opção 2: Netlify (Alternativa para Frontend)

1. Faça build do projeto: `pnpm run build`
2. Acesse https://netlify.com
3. Arraste a pasta `dist` para o deploy
4. Configure as variáveis de ambiente

### Opção 3: Railway (Para Backend)

1. Acesse https://railway.app
2. Conecte seu repositório GitHub
3. Configure as variáveis de ambiente
4. Deploy automático será configurado

### Opção 4: Heroku (Para Backend)

1. Instale a CLI do Heroku
2. Crie um app: `heroku create seu-app-name`
3. Configure as variáveis: `heroku config:set SUPABASE_URL=...`
4. Deploy: `git push heroku main`

## Configuração de Domínio e SSL

### 1. Configurar Domínio Customizado

1. No provedor de hospedagem, adicione seu domínio
2. Configure os registros DNS conforme instruções
3. Aguarde a propagação (pode levar até 48h)

### 2. Configurar SSL

A maioria dos provedores (Vercel, Netlify, Railway) configura SSL automaticamente.

## Configurações de Segurança

### 1. Políticas de Segurança do Supabase

Verifique se as políticas RLS estão ativas:

```sql
-- Verificar se RLS está habilitado
SELECT schemaname, tablename, rowsecurity 
FROM pg_tables 
WHERE schemaname = 'public';
```

### 2. Configurar CORS

No backend, certifique-se de que apenas domínios autorizados podem acessar a API:

```python
CORS_ORIGINS=https://seu-dominio.com,https://www.seu-dominio.com
```

### 3. Variáveis de Ambiente Seguras

- Nunca commite arquivos `.env` no Git
- Use chaves secretas fortes
- Rotacione chaves periodicamente

## Monitoramento e Logs

### 1. Logs do Supabase

1. Acesse "Logs" no dashboard do Supabase
2. Configure alertas para erros críticos
3. Monitore uso de recursos

### 2. Logs da Aplicação

Configure logs estruturados no backend:

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## Backup e Recuperação

### 1. Backup do Banco de Dados

O Supabase faz backups automáticos, mas você pode fazer backups manuais:

1. Acesse "Settings" > "Database"
2. Use a opção "Download backup"
3. Configure backups automáticos se disponível no seu plano

### 2. Backup do Código

- Mantenha o código em repositório Git
- Use tags para versões estáveis
- Configure CI/CD para deploys automáticos

## Solução de Problemas

### Problemas Comuns

1. **Erro de CORS**: Verifique as configurações de CORS no backend
2. **Erro de autenticação**: Verifique as chaves do Supabase
3. **Erro de conexão**: Verifique as URLs e variáveis de ambiente

### Logs de Debug

Para debug, configure:

```env
FLASK_ENV=development
LOG_LEVEL=DEBUG
```

### Contato para Suporte

- Documentação do Supabase: https://supabase.com/docs
- Comunidade: https://github.com/supabase/supabase/discussions
- Discord: https://discord.supabase.com

## Checklist de Implantação

- [ ] Projeto Supabase criado e configurado
- [ ] Banco de dados configurado com esquema e políticas
- [ ] Backend configurado e testado
- [ ] Frontend configurado e testado
- [ ] Variáveis de ambiente configuradas
- [ ] Deploy em produção realizado
- [ ] Domínio e SSL configurados
- [ ] Monitoramento configurado
- [ ] Backup configurado
- [ ] Testes de aceitação realizados

## Próximos Passos

Após a implantação bem-sucedida:

1. Configure usuários administradores
2. Importe dados existentes (se aplicável)
3. Treine usuários finais
4. Configure monitoramento contínuo
5. Planeje atualizações futuras


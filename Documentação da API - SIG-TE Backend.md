# Documentação da API - SIG-TE Backend

## Visão Geral

A API do SIG-TE fornece endpoints RESTful para gerenciar todas as funcionalidades do Sistema Integrado de Gestão de Transporte Escolar.

**Base URL**: `https://sua-api.com/api`

## Autenticação

A API usa autenticação baseada em JWT fornecida pelo Supabase Auth.

### Headers Necessários

```http
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

### Obter Token de Acesso

```http
POST /auth/login
Content-Type: application/json

{
  "email": "usuario@exemplo.com",
  "password": "senha123"
}
```

**Resposta de Sucesso:**
```json
{
  "success": true,
  "message": "Login realizado com sucesso",
  "data": {
    "user": {
      "id": "uuid",
      "email": "usuario@exemplo.com",
      "user_metadata": {
        "nome_completo": "Nome do Usuário",
        "tipo_usuario": "MONITOR",
        "escola_id": "uuid"
      }
    },
    "session": {
      "access_token": "jwt_token_aqui",
      "refresh_token": "refresh_token_aqui",
      "expires_at": 1234567890
    }
  }
}
```

## Endpoints de Autenticação

### POST /auth/login
Realiza login do usuário.

**Parâmetros:**
- `email` (string, obrigatório): Email do usuário
- `password` (string, obrigatório): Senha do usuário

### POST /auth/register
Registra novo usuário (apenas para secretários).

**Parâmetros:**
- `email` (string, obrigatório): Email do usuário
- `password` (string, obrigatório): Senha do usuário
- `nome_completo` (string, obrigatório): Nome completo
- `tipo_usuario` (string, obrigatório): MONITOR ou SECRETARIO
- `escola_id` (string, obrigatório): ID da escola

### POST /auth/logout
Realiza logout do usuário.

### GET /auth/me
Retorna informações do usuário autenticado.

## Endpoints de Alunos

### GET /alunos
Lista alunos com filtros opcionais.

**Parâmetros de Query:**
- `rota_id` (string): Filtrar por rota
- `status` (string): Filtrar por status (ATIVO, INATIVO)
- `page` (number): Página (padrão: 1)
- `limit` (number): Itens por página (padrão: 50)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "nome_completo": "João Silva",
      "ra_aluno": "123456",
      "data_nascimento": "2010-05-15",
      "endereco": "Rua das Flores, 123",
      "telefone_responsavel": "(11) 99999-9999",
      "nome_responsavel": "Maria Silva",
      "rota_id": "uuid",
      "status": "ATIVO",
      "created_at": "2024-01-01T00:00:00Z",
      "rotas": {
        "codigo_rota": "R001",
        "nome_rota": "Rota Centro"
      }
    }
  ],
  "total": 100,
  "page": 1,
  "limit": 50
}
```

### GET /alunos/{id}
Retorna detalhes de um aluno específico.

### POST /alunos
Cria novo aluno.

**Parâmetros:**
```json
{
  "nome_completo": "João Silva",
  "ra_aluno": "123456",
  "data_nascimento": "2010-05-15",
  "endereco": "Rua das Flores, 123",
  "telefone_responsavel": "(11) 99999-9999",
  "nome_responsavel": "Maria Silva",
  "rota_id": "uuid",
  "observacoes": "Observações especiais"
}
```

### PUT /alunos/{id}
Atualiza dados de um aluno.

### DELETE /alunos/{id}
Remove um aluno (soft delete).

### PATCH /alunos/{id}/status
Altera status de um aluno.

**Parâmetros:**
```json
{
  "status": "INATIVO"
}
```

## Endpoints de Frequência

### GET /frequencia
Lista registros de frequência com filtros.

**Parâmetros de Query:**
- `aluno_id` (string): Filtrar por aluno
- `rota_id` (string): Filtrar por rota
- `monitor_id` (string): Filtrar por monitor
- `data_frequencia` (string): Data específica (YYYY-MM-DD)
- `start_date` (string): Data inicial do período
- `end_date` (string): Data final do período
- `tipo_viagem` (string): IDA ou VOLTA
- `status_frequencia` (string): PRESENTE ou AUSENTE

### POST /frequencia
Registra frequência de um aluno.

**Parâmetros:**
```json
{
  "aluno_id": "uuid",
  "rota_id": "uuid",
  "data_frequencia": "2024-01-15",
  "tipo_viagem": "IDA",
  "status_frequencia": "PRESENTE",
  "observacoes": "Observações do registro"
}
```

### POST /frequencia/bulk
Registra frequência de múltiplos alunos.

**Parâmetros:**
```json
{
  "records": [
    {
      "aluno_id": "uuid1",
      "rota_id": "uuid",
      "data_frequencia": "2024-01-15",
      "tipo_viagem": "IDA",
      "status_frequencia": "PRESENTE"
    },
    {
      "aluno_id": "uuid2",
      "rota_id": "uuid",
      "data_frequencia": "2024-01-15",
      "tipo_viagem": "IDA",
      "status_frequencia": "AUSENTE"
    }
  ]
}
```

### GET /frequencia/route/{rota_id}/daily
Retorna frequência diária de uma rota.

**Parâmetros de Query:**
- `date` (string): Data (padrão: hoje)

### GET /frequencia/summary
Retorna resumo de frequência por período.

**Parâmetros de Query:**
- `start_date` (string): Data inicial
- `end_date` (string): Data final
- `rota_id` (string): Filtrar por rota
- `monitor_id` (string): Filtrar por monitor

### GET /frequencia/student/{aluno_id}/history
Retorna histórico de frequência de um aluno.

## Endpoints de Rotas

### GET /rotas
Lista rotas com filtros opcionais.

**Parâmetros de Query:**
- `escola_id` (string): Filtrar por escola
- `monitor_id` (string): Filtrar por monitor
- `status` (string): Filtrar por status (padrão: ATIVO)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "codigo_rota": "R001",
      "nome_rota": "Rota Centro",
      "escola_id": "uuid",
      "veiculo_id": "uuid",
      "monitor_id": "uuid",
      "turno": "MANHA",
      "vagas_totais": 30,
      "status": "ATIVO",
      "escolas": {
        "nome_escola": "Escola Municipal"
      },
      "veiculos": {
        "placa": "ABC-1234",
        "modelo": "Ônibus Escolar"
      },
      "usuarios": {
        "nome_completo": "Monitor Silva"
      },
      "capacidade": {
        "vagas_totais": 30,
        "alunos_ativos": 25,
        "acompanhantes": 2,
        "ocupacao_total": 27,
        "vagas_disponiveis": 3,
        "percentual_ocupacao": 90.0
      }
    }
  ]
}
```

### GET /rotas/{id}
Retorna detalhes de uma rota específica.

### POST /rotas
Cria nova rota.

**Parâmetros:**
```json
{
  "codigo_rota": "R001",
  "nome_rota": "Rota Centro",
  "escola_id": "uuid",
  "veiculo_id": "uuid",
  "monitor_id": "uuid",
  "turno": "MANHA",
  "vagas_totais": 30,
  "observacoes": "Observações da rota"
}
```

### PUT /rotas/{id}
Atualiza dados de uma rota.

### DELETE /rotas/{id}
Remove uma rota.

### PATCH /rotas/{id}/status
Altera status de uma rota.

### GET /rotas/{id}/capacity
Retorna informações de capacidade da rota.

### GET /rotas/{id}/students
Lista alunos de uma rota.

### GET /rotas/{id}/attendance
Retorna resumo de frequência da rota.

### GET /rotas/available-monitors
Lista monitores disponíveis para atribuição.

### POST /rotas/validate-codigo
Valida se código da rota está disponível.

## Códigos de Status HTTP

- `200` - Sucesso
- `201` - Criado com sucesso
- `400` - Erro de validação
- `401` - Não autenticado
- `403` - Acesso negado
- `404` - Recurso não encontrado
- `500` - Erro interno do servidor

## Estrutura de Resposta Padrão

### Sucesso
```json
{
  "success": true,
  "message": "Operação realizada com sucesso",
  "data": { /* dados da resposta */ }
}
```

### Erro
```json
{
  "success": false,
  "error": "Descrição do erro",
  "details": { /* detalhes adicionais se aplicável */ }
}
```

## Paginação

Endpoints que retornam listas suportam paginação:

**Parâmetros:**
- `page` (number): Número da página (padrão: 1)
- `limit` (number): Itens por página (padrão: 50, máximo: 100)

**Resposta:**
```json
{
  "success": true,
  "data": [ /* itens da página */ ],
  "total": 150,
  "page": 1,
  "limit": 50
}
```

## Filtros e Ordenação

### Filtros Comuns
- `status`: Filtrar por status (ATIVO, INATIVO)
- `created_at_gte`: Criado após data
- `created_at_lte`: Criado antes da data

### Ordenação
Use o parâmetro `sort` com formato `campo:direção`:
- `sort=nome_completo:asc`
- `sort=created_at:desc`

## Rate Limiting

A API implementa rate limiting para prevenir abuso:
- 100 requisições por minuto por IP
- 1000 requisições por hora por usuário autenticado

## Webhooks

Para eventos em tempo real, a API suporta webhooks do Supabase:

### Eventos Disponíveis
- `aluno.created` - Novo aluno criado
- `aluno.updated` - Aluno atualizado
- `frequencia.created` - Nova frequência registrada
- `rota.updated` - Rota atualizada

### Configuração
Configure webhooks no dashboard do Supabase em Database > Webhooks.

## Exemplos de Uso

### Registrar Frequência Diária

```javascript
// Registrar presença de um aluno
const response = await fetch('/api/frequencia', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    aluno_id: 'uuid-do-aluno',
    rota_id: 'uuid-da-rota',
    data_frequencia: '2024-01-15',
    tipo_viagem: 'IDA',
    status_frequencia: 'PRESENTE'
  })
});

const data = await response.json();
```

### Listar Alunos de uma Rota

```javascript
const response = await fetch('/api/alunos?rota_id=uuid-da-rota&status=ATIVO', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const { data: alunos } = await response.json();
```

### Obter Resumo de Frequência

```javascript
const response = await fetch('/api/frequencia/summary?start_date=2024-01-01&end_date=2024-01-31', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const { data: summary } = await response.json();
```

## Versionamento

A API usa versionamento semântico. A versão atual é `v1`.

Para futuras versões, use o header:
```http
API-Version: v2
```

## Suporte

Para dúvidas sobre a API:
- Consulte esta documentação
- Verifique os logs de erro
- Entre em contato com o suporte técnico


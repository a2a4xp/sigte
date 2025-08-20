# Guia de Testes - SIG-TE

## Visão Geral

Este guia descreve a estratégia de testes para o Sistema Integrado de Gestão de Transporte Escolar (SIG-TE), incluindo testes unitários, de integração e end-to-end.

## Estrutura de Testes

### Backend (Python/Flask)
```
sig-te-backend/
├── tests/
│   ├── unit/
│   │   ├── test_models/
│   │   ├── test_routes/
│   │   └── test_utils/
│   ├── integration/
│   │   ├── test_api/
│   │   └── test_database/
│   └── fixtures/
│       ├── sample_data.py
│       └── test_config.py
```

### Frontend (React)
```
sig-te-frontend/
├── src/
│   ├── __tests__/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── stores/
│   │   └── utils/
│   └── test-utils/
│       ├── setup.js
│       └── mocks.js
```

## Configuração do Ambiente de Testes

### Backend

#### 1. Instalar Dependências de Teste

```bash
cd sig-te-backend
pip install pytest pytest-flask pytest-cov python-dotenv
```

#### 2. Configurar Arquivo de Teste

Criar `tests/conftest.py`:

```python
import pytest
import os
from src.main import create_app
from src.supabase_client import get_supabase

@pytest.fixture
def app():
    """Create application for testing."""
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    return app

@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()

@pytest.fixture
def supabase_client():
    """Get Supabase client for testing."""
    return get_supabase()

@pytest.fixture
def sample_user():
    """Sample user data for testing."""
    return {
        'email': 'test@example.com',
        'password': 'test123',
        'nome_completo': 'Usuário Teste',
        'tipo_usuario': 'MONITOR',
        'escola_id': 'test-escola-id'
    }

@pytest.fixture
def sample_aluno():
    """Sample student data for testing."""
    return {
        'nome_completo': 'João Silva',
        'ra_aluno': '123456',
        'data_nascimento': '2010-05-15',
        'endereco': 'Rua das Flores, 123',
        'telefone_responsavel': '(11) 99999-9999',
        'nome_responsavel': 'Maria Silva',
        'rota_id': 'test-rota-id'
    }
```

#### 3. Configurar Ambiente de Teste

Criar `.env.test`:

```env
FLASK_ENV=testing
SUPABASE_URL=https://test.supabase.co
SUPABASE_KEY=test_key
SUPABASE_SERVICE_KEY=test_service_key
SECRET_KEY=test_secret_key
```

### Frontend

#### 1. Instalar Dependências de Teste

```bash
cd sig-te-frontend
pnpm add -D @testing-library/react @testing-library/jest-dom @testing-library/user-event vitest jsdom
```

#### 2. Configurar Vitest

Criar `vitest.config.js`:

```javascript
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test-utils/setup.js'],
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
})
```

#### 3. Configurar Setup de Testes

Criar `src/test-utils/setup.js`:

```javascript
import '@testing-library/jest-dom'
import { vi } from 'vitest'

// Mock Supabase
vi.mock('../lib/supabase', () => ({
  supabase: {
    auth: {
      signInWithPassword: vi.fn(),
      signUp: vi.fn(),
      signOut: vi.fn(),
      getUser: vi.fn(),
      onAuthStateChange: vi.fn(),
    },
    from: vi.fn(() => ({
      select: vi.fn(() => ({
        eq: vi.fn(() => ({
          execute: vi.fn(),
        })),
      })),
    })),
  },
  auth: {
    signIn: vi.fn(),
    signUp: vi.fn(),
    signOut: vi.fn(),
    getCurrentUser: vi.fn(),
    onAuthStateChange: vi.fn(),
  },
  db: {
    getAlunos: vi.fn(),
    getRotas: vi.fn(),
    getFrequencia: vi.fn(),
  },
}))
```

## Testes Unitários

### Backend - Modelos

Criar `tests/unit/test_models/test_aluno.py`:

```python
import pytest
from src.models.aluno import Aluno

class TestAlunoModel:
    def test_validate_aluno_data_success(self, sample_aluno):
        """Test successful validation of student data."""
        errors = Aluno.validate_aluno_data(sample_aluno)
        assert errors == {}
    
    def test_validate_aluno_data_missing_required_fields(self):
        """Test validation with missing required fields."""
        data = {'nome_completo': 'João Silva'}
        errors = Aluno.validate_aluno_data(data)
        
        assert 'ra_aluno' in errors
        assert 'data_nascimento' in errors
        assert 'endereco' in errors
    
    def test_validate_aluno_data_invalid_ra(self, sample_aluno):
        """Test validation with invalid RA."""
        sample_aluno['ra_aluno'] = ''
        errors = Aluno.validate_aluno_data(sample_aluno)
        
        assert 'ra_aluno' in errors
    
    def test_validate_aluno_data_invalid_date(self, sample_aluno):
        """Test validation with invalid birth date."""
        sample_aluno['data_nascimento'] = 'invalid-date'
        errors = Aluno.validate_aluno_data(sample_aluno)
        
        assert 'data_nascimento' in errors
```

### Backend - Rotas

Criar `tests/unit/test_routes/test_auth.py`:

```python
import pytest
import json

class TestAuthRoutes:
    def test_login_success(self, client, sample_user):
        """Test successful login."""
        response = client.post('/api/auth/login', 
                             data=json.dumps({
                                 'email': sample_user['email'],
                                 'password': sample_user['password']
                             }),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials."""
        response = client.post('/api/auth/login',
                             data=json.dumps({
                                 'email': 'invalid@example.com',
                                 'password': 'wrongpassword'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_login_missing_data(self, client):
        """Test login with missing data."""
        response = client.post('/api/auth/login',
                             data=json.dumps({}),
                             content_type='application/json')
        
        assert response.status_code == 400
```

### Frontend - Componentes

Criar `src/__tests__/components/LoginForm.test.jsx`:

```javascript
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { vi } from 'vitest'
import LoginForm from '../../components/Auth/LoginForm'
import useAuthStore from '../../stores/authStore'

// Mock the auth store
vi.mock('../../stores/authStore')

const renderWithRouter = (component) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  )
}

describe('LoginForm', () => {
  beforeEach(() => {
    useAuthStore.mockReturnValue({
      signIn: vi.fn(),
      loading: false,
      error: null,
      clearError: vi.fn(),
    })
  })

  test('renders login form', () => {
    renderWithRouter(<LoginForm />)
    
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/senha/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /entrar/i })).toBeInTheDocument()
  })

  test('submits form with valid data', async () => {
    const mockSignIn = vi.fn().mockResolvedValue({ success: true })
    useAuthStore.mockReturnValue({
      signIn: mockSignIn,
      loading: false,
      error: null,
      clearError: vi.fn(),
    })

    renderWithRouter(<LoginForm />)
    
    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: 'test@example.com' }
    })
    fireEvent.change(screen.getByLabelText(/senha/i), {
      target: { value: 'password123' }
    })
    
    fireEvent.click(screen.getByRole('button', { name: /entrar/i }))
    
    await waitFor(() => {
      expect(mockSignIn).toHaveBeenCalledWith('test@example.com', 'password123')
    })
  })

  test('displays validation errors', async () => {
    renderWithRouter(<LoginForm />)
    
    fireEvent.click(screen.getByRole('button', { name: /entrar/i }))
    
    await waitFor(() => {
      expect(screen.getByText(/email inválido/i)).toBeInTheDocument()
    })
  })
})
```

### Frontend - Stores

Criar `src/__tests__/stores/authStore.test.js`:

```javascript
import { renderHook, act } from '@testing-library/react'
import { vi } from 'vitest'
import useAuthStore from '../../stores/authStore'

describe('useAuthStore', () => {
  beforeEach(() => {
    // Reset store state
    useAuthStore.setState({
      user: null,
      session: null,
      loading: false,
      error: null,
    })
  })

  test('initial state', () => {
    const { result } = renderHook(() => useAuthStore())
    
    expect(result.current.user).toBeNull()
    expect(result.current.session).toBeNull()
    expect(result.current.loading).toBe(false)
    expect(result.current.error).toBeNull()
  })

  test('signIn success', async () => {
    const { result } = renderHook(() => useAuthStore())
    
    await act(async () => {
      const response = await result.current.signIn('test@example.com', 'password')
      expect(response.success).toBe(true)
    })
  })

  test('signOut', async () => {
    const { result } = renderHook(() => useAuthStore())
    
    // Set initial authenticated state
    act(() => {
      useAuthStore.setState({
        user: { id: '1', email: 'test@example.com' },
        session: { access_token: 'token' }
      })
    })
    
    await act(async () => {
      await result.current.signOut()
    })
    
    expect(result.current.user).toBeNull()
    expect(result.current.session).toBeNull()
  })
})
```

## Testes de Integração

### Backend - API

Criar `tests/integration/test_api/test_alunos_api.py`:

```python
import pytest
import json

class TestAlunosAPI:
    def test_create_aluno_integration(self, client, auth_headers, sample_aluno):
        """Test creating a student through API."""
        response = client.post('/api/alunos',
                             data=json.dumps(sample_aluno),
                             headers=auth_headers,
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['nome_completo'] == sample_aluno['nome_completo']
    
    def test_get_alunos_integration(self, client, auth_headers):
        """Test getting students list through API."""
        response = client.get('/api/alunos', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data
        assert isinstance(data['data'], list)
    
    def test_update_aluno_integration(self, client, auth_headers, sample_aluno):
        """Test updating a student through API."""
        # First create a student
        create_response = client.post('/api/alunos',
                                    data=json.dumps(sample_aluno),
                                    headers=auth_headers,
                                    content_type='application/json')
        
        created_aluno = json.loads(create_response.data)['data']
        aluno_id = created_aluno['id']
        
        # Update the student
        update_data = {'nome_completo': 'João Silva Atualizado'}
        response = client.put(f'/api/alunos/{aluno_id}',
                            data=json.dumps(update_data),
                            headers=auth_headers,
                            content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['nome_completo'] == 'João Silva Atualizado'
```

### Frontend - Integração com API

Criar `src/__tests__/integration/api.test.js`:

```javascript
import { render, screen, waitFor } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { vi } from 'vitest'
import Dashboard from '../../pages/Dashboard'

// Mock fetch
global.fetch = vi.fn()

const renderWithRouter = (component) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  )
}

describe('API Integration', () => {
  beforeEach(() => {
    fetch.mockClear()
  })

  test('Dashboard loads data from API', async () => {
    // Mock API responses
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        success: true,
        data: {
          alunos: 150,
          rotas: 10,
          monitores: 5,
          incidentes: 2
        }
      })
    })

    renderWithRouter(<Dashboard />)
    
    await waitFor(() => {
      expect(screen.getByText('150')).toBeInTheDocument() // Alunos count
      expect(screen.getByText('10')).toBeInTheDocument()  // Rotas count
    })
    
    expect(fetch).toHaveBeenCalledWith('/api/dashboard/stats')
  })
})
```

## Testes End-to-End

### Configuração do Playwright

Instalar Playwright:

```bash
cd sig-te-frontend
pnpm add -D @playwright/test
npx playwright install
```

Criar `playwright.config.js`:

```javascript
import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
  ],
  webServer: {
    command: 'pnpm run dev',
    url: 'http://localhost:5173',
    reuseExistingServer: !process.env.CI,
  },
})
```

### Testes E2E

Criar `e2e/auth.spec.js`:

```javascript
import { test, expect } from '@playwright/test'

test.describe('Authentication', () => {
  test('user can login and logout', async ({ page }) => {
    await page.goto('/')
    
    // Should redirect to login
    await expect(page).toHaveURL('/login')
    
    // Fill login form
    await page.fill('[data-testid="email-input"]', 'test@example.com')
    await page.fill('[data-testid="password-input"]', 'password123')
    await page.click('[data-testid="login-button"]')
    
    // Should redirect to dashboard
    await expect(page).toHaveURL('/dashboard')
    await expect(page.locator('h1')).toContainText('Dashboard')
    
    // Logout
    await page.click('[data-testid="user-menu"]')
    await page.click('[data-testid="logout-button"]')
    
    // Should redirect to login
    await expect(page).toHaveURL('/login')
  })
})
```

Criar `e2e/alunos.spec.js`:

```javascript
import { test, expect } from '@playwright/test'

test.describe('Student Management', () => {
  test.beforeEach(async ({ page }) => {
    // Login before each test
    await page.goto('/login')
    await page.fill('[data-testid="email-input"]', 'secretario@example.com')
    await page.fill('[data-testid="password-input"]', 'password123')
    await page.click('[data-testid="login-button"]')
    await expect(page).toHaveURL('/dashboard')
  })

  test('can create new student', async ({ page }) => {
    await page.goto('/alunos')
    
    // Click new student button
    await page.click('[data-testid="new-student-button"]')
    
    // Fill form
    await page.fill('[data-testid="nome-input"]', 'João Silva')
    await page.fill('[data-testid="ra-input"]', '123456')
    await page.fill('[data-testid="nascimento-input"]', '2010-05-15')
    await page.fill('[data-testid="endereco-input"]', 'Rua das Flores, 123')
    await page.fill('[data-testid="telefone-input"]', '(11) 99999-9999')
    await page.fill('[data-testid="responsavel-input"]', 'Maria Silva')
    
    // Select route
    await page.selectOption('[data-testid="rota-select"]', 'rota-1')
    
    // Submit form
    await page.click('[data-testid="save-button"]')
    
    // Should show success message
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Should appear in list
    await expect(page.locator('text=João Silva')).toBeVisible()
  })
})
```

## Executando os Testes

### Backend

```bash
cd sig-te-backend

# Executar todos os testes
pytest

# Executar com coverage
pytest --cov=src

# Executar testes específicos
pytest tests/unit/test_models/
pytest tests/integration/

# Executar com verbose
pytest -v

# Executar testes em paralelo
pytest -n auto
```

### Frontend

```bash
cd sig-te-frontend

# Executar testes unitários
pnpm test

# Executar com coverage
pnpm test:coverage

# Executar em modo watch
pnpm test:watch

# Executar testes E2E
pnpm test:e2e

# Executar E2E em modo headed
pnpm test:e2e:headed
```

## Configuração de CI/CD

### GitHub Actions

Criar `.github/workflows/test.yml`:

```yaml
name: Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd sig-te-backend
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        cd sig-te-backend
        pytest --cov=src --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./sig-te-backend/coverage.xml

  frontend-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install pnpm
      uses: pnpm/action-setup@v2
      with:
        version: 8
    
    - name: Install dependencies
      run: |
        cd sig-te-frontend
        pnpm install
    
    - name: Run tests
      run: |
        cd sig-te-frontend
        pnpm test:coverage
    
    - name: Run E2E tests
      run: |
        cd sig-te-frontend
        pnpm test:e2e
```

## Métricas de Qualidade

### Coverage Targets
- Backend: Mínimo 80% de cobertura
- Frontend: Mínimo 75% de cobertura

### Performance Targets
- Tempo de resposta da API: < 200ms
- Tempo de carregamento da página: < 3s
- Lighthouse Score: > 90

## Debugging de Testes

### Backend
```bash
# Debug com pdb
pytest --pdb

# Debug específico
pytest -s tests/unit/test_models/test_aluno.py::TestAlunoModel::test_validate_aluno_data_success
```

### Frontend
```bash
# Debug com browser
pnpm test:e2e:debug

# Debug unitário
pnpm test --reporter=verbose
```

## Boas Práticas

1. **Isolamento**: Cada teste deve ser independente
2. **Nomenclatura**: Use nomes descritivos para testes
3. **Arrange-Act-Assert**: Organize testes claramente
4. **Mocks**: Use mocks para dependências externas
5. **Data**: Use fixtures para dados de teste
6. **Cleanup**: Limpe dados após cada teste
7. **Performance**: Mantenha testes rápidos
8. **Documentação**: Documente testes complexos

## Troubleshooting

### Problemas Comuns

1. **Testes falhando intermitentemente**: Verificar condições de corrida
2. **Mocks não funcionando**: Verificar importações e configuração
3. **Dados de teste conflitando**: Usar transações ou cleanup adequado
4. **E2E lentos**: Otimizar seletores e aguardar elementos

### Logs de Debug

Configure logs detalhados para debugging:

```python
# Backend
import logging
logging.basicConfig(level=logging.DEBUG)
```

```javascript
// Frontend
console.log('Debug info:', data)
```


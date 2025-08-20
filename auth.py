"""
Authentication routes for SIG-TE Backend
"""
from flask import Blueprint, request, jsonify, session
from functools import wraps
import logging
from src.models.usuario import Usuario
from src.supabase_client import get_supabase

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check for Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token de acesso requerido'}), 401
        
        token = auth_header.split(' ')[1]
        
        try:
            # Verify token with Supabase
            supabase = get_supabase()
            user = supabase.auth.get_user(token)
            
            if not user:
                return jsonify({'error': 'Token inválido'}), 401
            
            # Get user data from our usuarios table
            usuario = Usuario.find_by_email(user.user.email)
            if not usuario or usuario.get('status') != 'ATIVO':
                return jsonify({'error': 'Usuário não encontrado ou inativo'}), 401
            
            # Add user to request context
            request.current_user = usuario
            
        except Exception as e:
            logger.error(f"Auth error: {str(e)}")
            return jsonify({'error': 'Erro de autenticação'}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function

def require_role(roles):
    """Decorator to require specific user roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({'error': 'Usuário não autenticado'}), 401
            
            user_role = request.current_user.get('tipo_usuario')
            if user_role not in roles:
                return jsonify({'error': 'Permissão insuficiente'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login endpoint"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email e senha são obrigatórios'}), 400
        
        email = data['email']
        password = data['password']
        
        # Authenticate with Supabase Auth
        supabase = get_supabase()
        auth_response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        
        if not auth_response.user:
            return jsonify({'error': 'Credenciais inválidas'}), 401
        
        # Get user data from our usuarios table
        usuario = Usuario.find_by_email(email)
        if not usuario:
            return jsonify({'error': 'Usuário não encontrado no sistema'}), 404
        
        if usuario.get('status') != 'ATIVO':
            return jsonify({'error': 'Usuário inativo'}), 401
        
        # Get user with escola info
        usuario_completo = Usuario.get_with_escola(usuario['id'])
        
        # Return user data and token
        return jsonify({
            'success': True,
            'user': {
                'id': usuario_completo['id'],
                'nome_completo': usuario_completo['nome_completo'],
                'email': usuario_completo['email'],
                'celular': usuario_completo['celular'],
                'tipo_usuario': usuario_completo['tipo_usuario'],
                'status': usuario_completo['status'],
                'escola': usuario_completo.get('escolas'),
                'created_at': usuario_completo['created_at']
            },
            'access_token': auth_response.session.access_token,
            'refresh_token': auth_response.session.refresh_token,
            'expires_at': auth_response.session.expires_at
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user endpoint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Validate required fields
        required_fields = ['nome_completo', 'email', 'password', 'celular', 'tipo_usuario']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} é obrigatório'}), 400
        
        # Create user in Supabase Auth
        supabase = get_supabase()
        auth_response = supabase.auth.sign_up({
            "email": data['email'],
            "password": data['password']
        })
        
        if not auth_response.user:
            return jsonify({'error': 'Erro ao criar usuário'}), 400
        
        # Create user in our usuarios table
        usuario_data = {
            'id': auth_response.user.id,  # Use Supabase Auth user ID
            'nome_completo': data['nome_completo'],
            'email': data['email'],
            'celular': data['celular'],
            'tipo_usuario': data['tipo_usuario'],
            'escola_id': data.get('escola_id'),
            'observacoes': data.get('observacoes')
        }
        
        usuario = Usuario.create_with_validation(usuario_data)
        
        return jsonify({
            'success': True,
            'message': 'Usuário criado com sucesso',
            'user': {
                'id': usuario['id'],
                'nome_completo': usuario['nome_completo'],
                'email': usuario['email'],
                'tipo_usuario': usuario['tipo_usuario']
            }
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Register error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/logout', methods=['POST'])
@require_auth
def logout():
    """Logout endpoint"""
    try:
        supabase = get_supabase()
        supabase.auth.sign_out()
        
        return jsonify({
            'success': True,
            'message': 'Logout realizado com sucesso'
        }), 200
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token"""
    try:
        data = request.get_json()
        
        if not data or not data.get('refresh_token'):
            return jsonify({'error': 'Refresh token é obrigatório'}), 400
        
        supabase = get_supabase()
        auth_response = supabase.auth.refresh_session(data['refresh_token'])
        
        if not auth_response.session:
            return jsonify({'error': 'Refresh token inválido'}), 401
        
        return jsonify({
            'success': True,
            'access_token': auth_response.session.access_token,
            'refresh_token': auth_response.session.refresh_token,
            'expires_at': auth_response.session.expires_at
        }), 200
        
    except Exception as e:
        logger.error(f"Refresh token error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/me', methods=['GET'])
@require_auth
def get_current_user():
    """Get current user information"""
    try:
        usuario = request.current_user
        usuario_completo = Usuario.get_with_escola(usuario['id'])
        
        # Get dashboard stats
        stats = Usuario.get_dashboard_stats(usuario['id'])
        
        return jsonify({
            'success': True,
            'user': {
                'id': usuario_completo['id'],
                'nome_completo': usuario_completo['nome_completo'],
                'email': usuario_completo['email'],
                'celular': usuario_completo['celular'],
                'tipo_usuario': usuario_completo['tipo_usuario'],
                'status': usuario_completo['status'],
                'escola': usuario_completo.get('escolas'),
                'observacoes': usuario_completo.get('observacoes'),
                'created_at': usuario_completo['created_at'],
                'updated_at': usuario_completo['updated_at']
            },
            'stats': stats
        }), 200
        
    except Exception as e:
        logger.error(f"Get current user error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@require_auth
def change_password():
    """Change user password"""
    try:
        data = request.get_json()
        
        if not data or not data.get('new_password'):
            return jsonify({'error': 'Nova senha é obrigatória'}), 400
        
        supabase = get_supabase()
        auth_response = supabase.auth.update_user({
            "password": data['new_password']
        })
        
        if not auth_response.user:
            return jsonify({'error': 'Erro ao alterar senha'}), 400
        
        return jsonify({
            'success': True,
            'message': 'Senha alterada com sucesso'
        }), 200
        
    except Exception as e:
        logger.error(f"Change password error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Request password reset"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email'):
            return jsonify({'error': 'Email é obrigatório'}), 400
        
        # Check if user exists in our system
        usuario = Usuario.find_by_email(data['email'])
        if not usuario:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        supabase = get_supabase()
        supabase.auth.reset_password_email(data['email'])
        
        return jsonify({
            'success': True,
            'message': 'Email de recuperação enviado'
        }), 200
        
    except Exception as e:
        logger.error(f"Reset password error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/verify-token', methods=['POST'])
def verify_token():
    """Verify if token is valid"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'valid': False}), 200
        
        token = auth_header.split(' ')[1]
        
        supabase = get_supabase()
        user = supabase.auth.get_user(token)
        
        if not user:
            return jsonify({'valid': False}), 200
        
        # Check if user exists in our system
        usuario = Usuario.find_by_email(user.user.email)
        if not usuario or usuario.get('status') != 'ATIVO':
            return jsonify({'valid': False}), 200
        
        return jsonify({'valid': True}), 200
        
    except Exception as e:
        logger.error(f"Verify token error: {str(e)}")
        return jsonify({'valid': False}), 200


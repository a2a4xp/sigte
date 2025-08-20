"""
Rotas routes for SIG-TE Backend
"""
from flask import Blueprint, request, jsonify
import logging
from src.models.rota import Rota
from src.models.escola import Escola
from src.models.usuario import Usuario
from src.routes.auth import require_auth, require_role

logger = logging.getLogger(__name__)

rotas_bp = Blueprint('rotas', __name__)

@rotas_bp.route('/', methods=['GET'])
@require_auth
def get_rotas():
    """Get rotas with filters"""
    try:
        # Get query parameters
        escola_id = request.args.get('escola_id')
        monitor_id = request.args.get('monitor_id')
        status = request.args.get('status', 'ATIVO')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        
        user = request.current_user
        
        # Apply user-based filters
        if user['tipo_usuario'] == 'MONITOR':
            # Monitors can only see their own routes
            monitor_id = user['id']
        elif user['tipo_usuario'] == 'SECRETARIO':
            # Secretarios can see routes from their school
            if not escola_id:
                escola_id = user.get('escola_id')
        
        # Build filters
        filters = {}
        if escola_id:
            filters['escola_id'] = escola_id
        if monitor_id:
            filters['monitor_id'] = monitor_id
        if status:
            filters['status'] = status
        
        # Get rotas
        rotas = Rota.find_all(filters)
        
        # Apply pagination
        total = len(rotas)
        offset = (page - 1) * limit
        rotas = rotas[offset:offset + limit]
        
        # Get detailed information for each route
        detailed_rotas = []
        for rota in rotas:
            detailed_rota = Rota.get_with_details(rota['id'])
            if detailed_rota:
                # Add capacity info
                capacity_info = Rota.get_capacity_info(rota['id'])
                detailed_rota['capacidade'] = capacity_info
                detailed_rotas.append(detailed_rota)
        
        return jsonify({
            'success': True,
            'data': detailed_rotas,
            'total': total,
            'page': page,
            'limit': limit
        }), 200
        
    except Exception as e:
        logger.error(f"Get rotas error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>', methods=['GET'])
@require_auth
def get_rota(rota_id):
    """Get specific rota"""
    try:
        rota = Rota.get_with_details(rota_id)
        
        if not rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        # Check permissions
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            if rota['monitor_id'] != user['id']:
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if rota['escola_id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        
        # Add capacity info
        capacity_info = Rota.get_capacity_info(rota_id)
        rota['capacidade'] = capacity_info
        
        # Add students list
        students = Rota.get_students_list(rota_id)
        rota['alunos'] = students
        
        return jsonify({
            'success': True,
            'data': rota
        }), 200
        
    except Exception as e:
        logger.error(f"Get rota error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/', methods=['POST'])
@require_auth
@require_role(['SECRETARIO'])
def create_rota():
    """Create new rota"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        user = request.current_user
        
        # Ensure rota belongs to secretary's school
        if not data.get('escola_id'):
            data['escola_id'] = user.get('escola_id')
        elif data['escola_id'] != user.get('escola_id'):
            return jsonify({'error': 'Você só pode criar rotas para sua escola'}), 403
        
        rota = Rota.create_with_validation(data)
        
        # Get detailed rota info
        detailed_rota = Rota.get_with_details(rota['id'])
        
        return jsonify({
            'success': True,
            'message': 'Rota criada com sucesso',
            'data': detailed_rota
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create rota error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>', methods=['PUT'])
@require_auth
@require_role(['SECRETARIO'])
def update_rota(rota_id):
    """Update rota"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Check if rota exists and belongs to secretary's school
        current_rota = Rota.find_by_id(rota_id)
        if not current_rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if current_rota['escola_id'] != user.get('escola_id'):
            return jsonify({'error': 'Você só pode editar rotas da sua escola'}), 403
        
        # Prevent changing escola_id
        if 'escola_id' in data and data['escola_id'] != current_rota['escola_id']:
            return jsonify({'error': 'Não é possível alterar a escola da rota'}), 400
        
        rota = Rota.update_with_validation(rota_id, data)
        
        # Get detailed rota info
        detailed_rota = Rota.get_with_details(rota['id'])
        
        return jsonify({
            'success': True,
            'message': 'Rota atualizada com sucesso',
            'data': detailed_rota
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Update rota error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>', methods=['DELETE'])
@require_auth
@require_role(['SECRETARIO'])
def delete_rota(rota_id):
    """Delete rota"""
    try:
        # Check if rota exists and belongs to secretary's school
        current_rota = Rota.find_by_id(rota_id)
        if not current_rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if current_rota['escola_id'] != user.get('escola_id'):
            return jsonify({'error': 'Você só pode excluir rotas da sua escola'}), 403
        
        # Check if rota has active students
        students = Rota.get_students_list(rota_id)
        if students:
            return jsonify({'error': 'Não é possível excluir rota com alunos cadastrados'}), 400
        
        Rota.delete(rota_id)
        
        return jsonify({
            'success': True,
            'message': 'Rota excluída com sucesso'
        }), 200
        
    except Exception as e:
        logger.error(f"Delete rota error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>/status', methods=['PATCH'])
@require_auth
@require_role(['SECRETARIO'])
def change_rota_status(rota_id):
    """Change rota status"""
    try:
        data = request.get_json()
        
        if not data or 'status' not in data:
            return jsonify({'error': 'Status não fornecido'}), 400
        
        # Check if rota exists and belongs to secretary's school
        current_rota = Rota.find_by_id(rota_id)
        if not current_rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if current_rota['escola_id'] != user.get('escola_id'):
            return jsonify({'error': 'Você só pode alterar status de rotas da sua escola'}), 403
        
        rota = Rota.change_status(rota_id, data['status'])
        
        return jsonify({
            'success': True,
            'message': f'Status da rota alterado para {data["status"]}',
            'data': rota
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Change rota status error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>/capacity', methods=['GET'])
@require_auth
def get_rota_capacity(rota_id):
    """Get rota capacity information"""
    try:
        # Check if rota exists and user has permission
        rota = Rota.find_by_id(rota_id)
        if not rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            if rota['monitor_id'] != user['id']:
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if rota['escola_id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        
        capacity_info = Rota.get_capacity_info(rota_id)
        
        return jsonify({
            'success': True,
            'data': capacity_info
        }), 200
        
    except Exception as e:
        logger.error(f"Get rota capacity error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>/students', methods=['GET'])
@require_auth
def get_rota_students(rota_id):
    """Get students in rota"""
    try:
        # Check if rota exists and user has permission
        rota = Rota.find_by_id(rota_id)
        if not rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            if rota['monitor_id'] != user['id']:
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if rota['escola_id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        
        students = Rota.get_students_list(rota_id)
        
        return jsonify({
            'success': True,
            'data': students
        }), 200
        
    except Exception as e:
        logger.error(f"Get rota students error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/<rota_id>/attendance', methods=['GET'])
@require_auth
def get_rota_attendance(rota_id):
    """Get attendance summary for rota"""
    try:
        date_param = request.args.get('date')
        
        # Check if rota exists and user has permission
        rota = Rota.find_by_id(rota_id)
        if not rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            if rota['monitor_id'] != user['id']:
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if rota['escola_id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        
        attendance_summary = Rota.get_attendance_summary(rota_id, date_param)
        
        return jsonify({
            'success': True,
            'data': attendance_summary
        }), 200
        
    except Exception as e:
        logger.error(f"Get rota attendance error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/available-monitors', methods=['GET'])
@require_auth
@require_role(['SECRETARIO'])
def get_available_monitors():
    """Get available monitors for route assignment"""
    try:
        user = request.current_user
        escola_id = user.get('escola_id')
        
        if not escola_id:
            return jsonify({'error': 'Escola não identificada'}), 400
        
        # Get all monitors from the school
        monitors = Usuario.find_all({
            'escola_id': escola_id,
            'tipo_usuario': 'MONITOR',
            'status': 'ATIVO'
        })
        
        # Get monitors that already have routes
        assigned_monitors = set()
        rotas = Rota.find_by_escola(escola_id)
        for rota in rotas:
            if rota.get('monitor_id') and rota.get('status') == 'ATIVO':
                assigned_monitors.add(rota['monitor_id'])
        
        # Mark availability
        for monitor in monitors:
            monitor['disponivel'] = monitor['id'] not in assigned_monitors
            monitor['rotas_ativas'] = len([r for r in rotas if r.get('monitor_id') == monitor['id'] and r.get('status') == 'ATIVO'])
        
        return jsonify({
            'success': True,
            'data': monitors
        }), 200
        
    except Exception as e:
        logger.error(f"Get available monitors error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@rotas_bp.route('/validate-codigo', methods=['POST'])
@require_auth
@require_role(['SECRETARIO'])
def validate_codigo_rota():
    """Validate if route code is available"""
    try:
        data = request.get_json()
        
        if not data or not data.get('codigo_rota'):
            return jsonify({'error': 'Código da rota não fornecido'}), 400
        
        codigo_rota = data['codigo_rota']
        rota_id = data.get('rota_id')  # For updates
        
        existing_rota = Rota.find_by_codigo(codigo_rota)
        
        # Check if code is available
        if existing_rota and existing_rota.get('id') != rota_id:
            return jsonify({
                'success': False,
                'available': False,
                'message': 'Código da rota já está em uso'
            }), 200
        
        return jsonify({
            'success': True,
            'available': True,
            'message': 'Código da rota disponível'
        }), 200
        
    except Exception as e:
        logger.error(f"Validate codigo rota error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


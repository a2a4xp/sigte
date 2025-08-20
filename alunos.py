"""
Alunos routes for SIG-TE Backend
"""
from flask import Blueprint, request, jsonify
import logging
from src.models.aluno import Aluno
from src.models.rota import Rota
from src.routes.auth import require_auth, require_role

logger = logging.getLogger(__name__)

alunos_bp = Blueprint('alunos', __name__)

@alunos_bp.route('/', methods=['GET'])
@require_auth
def get_alunos():
    """Get alunos list with filters"""
    try:
        # Get query parameters
        rota_id = request.args.get('rota_id')
        escola_id = request.args.get('escola_id')
        status = request.args.get('status', 'ATIVO')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        search = request.args.get('search', '').strip()
        
        # Calculate offset
        offset = (page - 1) * limit
        
        # Build filters based on user role
        user = request.current_user
        filters = {}
        
        if user['tipo_usuario'] == 'MONITOR':
            # Monitors can only see students from their routes
            monitor_routes = Rota.find_all(filters={'monitor_id': user['id']})
            route_ids = [r['id'] for r in monitor_routes]
            if not route_ids:
                return jsonify({
                    'success': True,
                    'data': [],
                    'total': 0,
                    'page': page,
                    'limit': limit
                }), 200
            
            if rota_id and rota_id in route_ids:
                filters['rota_id'] = rota_id
            else:
                # Return students from all monitor's routes
                alunos = []
                total = 0
                for route_id in route_ids:
                    route_alunos = Aluno.find_by_rota(route_id, status)
                    alunos.extend(route_alunos)
                    total += len(route_alunos)
                
                # Apply search filter if provided
                if search:
                    alunos = [a for a in alunos if search.lower() in a['nome_completo'].lower() or search in a.get('ra_aluno', '')]
                    total = len(alunos)
                
                # Apply pagination
                alunos = alunos[offset:offset + limit]
                
                return jsonify({
                    'success': True,
                    'data': alunos,
                    'total': total,
                    'page': page,
                    'limit': limit
                }), 200
        
        elif user['tipo_usuario'] == 'SECRETARIO':
            # Secretarios can see students from their school
            if escola_id and escola_id != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta escola'}), 403
            
            escola_id = escola_id or user.get('escola_id')
            if escola_id:
                alunos = Aluno.get_by_escola(escola_id, status)
                
                # Apply rota filter if provided
                if rota_id:
                    alunos = [a for a in alunos if a.get('rota_id') == rota_id]
                
                # Apply search filter if provided
                if search:
                    alunos = [a for a in alunos if search.lower() in a['nome_completo'].lower() or search in a.get('ra_aluno', '')]
                
                total = len(alunos)
                
                # Apply pagination
                alunos = alunos[offset:offset + limit]
                
                return jsonify({
                    'success': True,
                    'data': alunos,
                    'total': total,
                    'page': page,
                    'limit': limit
                }), 200
        
        # If specific filters provided, use them
        if rota_id:
            filters['rota_id'] = rota_id
        if status:
            filters['status'] = status
        
        # Get alunos with filters
        alunos = Aluno.find_all(
            filters=filters,
            order_by='nome_completo',
            limit=limit,
            offset=offset
        )
        
        # Apply search filter if provided (this should ideally be done in the database)
        if search:
            alunos = [a for a in alunos if search.lower() in a['nome_completo'].lower() or search in a.get('ra_aluno', '')]
        
        # Get total count
        total = Aluno.count(filters)
        
        return jsonify({
            'success': True,
            'data': alunos,
            'total': total,
            'page': page,
            'limit': limit
        }), 200
        
    except Exception as e:
        logger.error(f"Get alunos error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>', methods=['GET'])
@require_auth
def get_aluno(aluno_id):
    """Get specific aluno with full information"""
    try:
        aluno = Aluno.get_with_rota_info(aluno_id)
        
        if not aluno:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        # Check permissions
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            # Check if monitor is assigned to this route
            if aluno['rotas']['usuarios']['id'] != user['id']:
                return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        elif user['tipo_usuario'] == 'SECRETARIO':
            # Check if aluno belongs to secretary's school
            if aluno['rotas']['escolas']['id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        # Get attendance summary
        attendance_summary = Aluno.get_attendance_summary(aluno_id)
        aluno['attendance_summary'] = attendance_summary
        
        return jsonify({
            'success': True,
            'data': aluno
        }), 200
        
    except Exception as e:
        logger.error(f"Get aluno error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/', methods=['POST'])
@require_auth
@require_role(['SECRETARIO'])
def create_aluno():
    """Create new aluno"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Check if rota belongs to secretary's school
        user = request.current_user
        if data.get('rota_id'):
            rota = Rota.find_by_id(data['rota_id'])
            if not rota or rota.get('escola_id') != user.get('escola_id'):
                return jsonify({'error': 'Rota não pertence à sua escola'}), 403
        
        aluno = Aluno.create_with_validation(data)
        
        # Get full aluno info
        aluno_completo = Aluno.get_with_rota_info(aluno['id'])
        
        return jsonify({
            'success': True,
            'message': 'Aluno criado com sucesso',
            'data': aluno_completo
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create aluno error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>', methods=['PUT'])
@require_auth
@require_role(['SECRETARIO'])
def update_aluno(aluno_id):
    """Update aluno"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        # Check if aluno exists and belongs to secretary's school
        aluno_atual = Aluno.get_with_rota_info(aluno_id)
        if not aluno_atual:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        user = request.current_user
        if aluno_atual['rotas']['escolas']['id'] != user.get('escola_id'):
            return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        # Check if new rota belongs to secretary's school
        if data.get('rota_id') and data['rota_id'] != aluno_atual['rota_id']:
            rota = Rota.find_by_id(data['rota_id'])
            if not rota or rota.get('escola_id') != user.get('escola_id'):
                return jsonify({'error': 'Nova rota não pertence à sua escola'}), 403
        
        aluno = Aluno.update_with_validation(aluno_id, data)
        
        # Get updated full aluno info
        aluno_completo = Aluno.get_with_rota_info(aluno['id'])
        
        return jsonify({
            'success': True,
            'message': 'Aluno atualizado com sucesso',
            'data': aluno_completo
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Update aluno error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>', methods=['DELETE'])
@require_auth
@require_role(['SECRETARIO'])
def delete_aluno(aluno_id):
    """Delete aluno (soft delete by changing status)"""
    try:
        # Check if aluno exists and belongs to secretary's school
        aluno = Aluno.get_with_rota_info(aluno_id)
        if not aluno:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        user = request.current_user
        if aluno['rotas']['escolas']['id'] != user.get('escola_id'):
            return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        # Soft delete by changing status
        Aluno.change_status(aluno_id, 'INATIVO')
        
        return jsonify({
            'success': True,
            'message': 'Aluno removido com sucesso'
        }), 200
        
    except Exception as e:
        logger.error(f"Delete aluno error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>/status', methods=['PATCH'])
@require_auth
@require_role(['SECRETARIO'])
def change_aluno_status(aluno_id):
    """Change aluno status"""
    try:
        data = request.get_json()
        
        if not data or not data.get('status'):
            return jsonify({'error': 'Status é obrigatório'}), 400
        
        # Check if aluno exists and belongs to secretary's school
        aluno = Aluno.get_with_rota_info(aluno_id)
        if not aluno:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        user = request.current_user
        if aluno['rotas']['escolas']['id'] != user.get('escola_id'):
            return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        updated_aluno = Aluno.change_status(aluno_id, data['status'])
        
        return jsonify({
            'success': True,
            'message': 'Status do aluno atualizado com sucesso',
            'data': updated_aluno
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Change aluno status error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>/transfer', methods=['POST'])
@require_auth
@require_role(['SECRETARIO'])
def transfer_aluno(aluno_id):
    """Transfer aluno to new route"""
    try:
        data = request.get_json()
        
        if not data or not data.get('new_rota_id'):
            return jsonify({'error': 'Nova rota é obrigatória'}), 400
        
        # Check if aluno exists and belongs to secretary's school
        aluno = Aluno.get_with_rota_info(aluno_id)
        if not aluno:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        user = request.current_user
        if aluno['rotas']['escolas']['id'] != user.get('escola_id'):
            return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        # Check if new rota belongs to secretary's school
        new_rota = Rota.find_by_id(data['new_rota_id'])
        if not new_rota or new_rota.get('escola_id') != user.get('escola_id'):
            return jsonify({'error': 'Nova rota não pertence à sua escola'}), 403
        
        updated_aluno = Aluno.transfer_to_route(aluno_id, data['new_rota_id'])
        
        # Get updated full aluno info
        aluno_completo = Aluno.get_with_rota_info(updated_aluno['id'])
        
        return jsonify({
            'success': True,
            'message': 'Aluno transferido com sucesso',
            'data': aluno_completo
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Transfer aluno error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/<aluno_id>/attendance', methods=['GET'])
@require_auth
def get_aluno_attendance(aluno_id):
    """Get aluno attendance history"""
    try:
        # Check if aluno exists and user has permission
        aluno = Aluno.get_with_rota_info(aluno_id)
        if not aluno:
            return jsonify({'error': 'Aluno não encontrado'}), 404
        
        user = request.current_user
        if user['tipo_usuario'] == 'MONITOR':
            if aluno['rotas']['usuarios']['id'] != user['id']:
                return jsonify({'error': 'Acesso negado a este aluno'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if aluno['rotas']['escolas']['id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a este aluno'}), 403
        
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Get attendance summary
        attendance_summary = Aluno.get_attendance_summary(aluno_id, start_date, end_date)
        
        # Get detailed attendance records
        from src.models.frequencia import Frequencia
        attendance_records = Frequencia.find_by_aluno(aluno_id, start_date, end_date)
        
        return jsonify({
            'success': True,
            'data': {
                'aluno': {
                    'id': aluno['id'],
                    'nome_completo': aluno['nome_completo'],
                    'ra_aluno': aluno['ra_aluno']
                },
                'summary': attendance_summary,
                'records': attendance_records
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Get aluno attendance error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/search', methods=['GET'])
@require_auth
def search_alunos():
    """Search alunos by name, RA, or CPF"""
    try:
        query = request.args.get('q', '').strip()
        
        if not query or len(query) < 2:
            return jsonify({'error': 'Query deve ter pelo menos 2 caracteres'}), 400
        
        user = request.current_user
        results = []
        
        if user['tipo_usuario'] == 'MONITOR':
            # Search in monitor's routes only
            monitor_routes = Rota.find_all(filters={'monitor_id': user['id']})
            for rota in monitor_routes:
                route_alunos = Aluno.find_by_rota(rota['id'], 'ATIVO')
                for aluno in route_alunos:
                    if (query.lower() in aluno['nome_completo'].lower() or 
                        query in aluno.get('ra_aluno', '') or 
                        query in aluno.get('cpf', '')):
                        results.append(aluno)
        
        elif user['tipo_usuario'] == 'SECRETARIO':
            # Search in secretary's school
            escola_id = user.get('escola_id')
            if escola_id:
                escola_alunos = Aluno.get_by_escola(escola_id, 'ATIVO')
                for aluno in escola_alunos:
                    if (query.lower() in aluno['nome_completo'].lower() or 
                        query in aluno.get('ra_aluno', '') or 
                        query in aluno.get('cpf', '')):
                        results.append(aluno)
        
        # Limit results
        results = results[:20]
        
        return jsonify({
            'success': True,
            'data': results,
            'total': len(results)
        }), 200
        
    except Exception as e:
        logger.error(f"Search alunos error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@alunos_bp.route('/route/<rota_id>/capacity', methods=['GET'])
@require_auth
def get_route_capacity(rota_id):
    """Get route capacity information"""
    try:
        # Check if user has permission to view this route
        user = request.current_user
        rota = Rota.find_by_id(rota_id)
        
        if not rota:
            return jsonify({'error': 'Rota não encontrada'}), 404
        
        if user['tipo_usuario'] == 'MONITOR':
            if rota['monitor_id'] != user['id']:
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        elif user['tipo_usuario'] == 'SECRETARIO':
            if rota['escola_id'] != user.get('escola_id'):
                return jsonify({'error': 'Acesso negado a esta rota'}), 403
        
        capacity_info = Aluno.get_route_capacity_info(rota_id)
        
        return jsonify({
            'success': True,
            'data': capacity_info
        }), 200
        
    except Exception as e:
        logger.error(f"Get route capacity error: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500


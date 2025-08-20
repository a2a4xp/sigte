"""
Rota model for SIG-TE
"""
from typing import Dict, List, Optional
from src.models.base import BaseModel, TimestampMixin

class Rota(BaseModel, TimestampMixin):
    """Rota model class"""
    
    table_name = "rotas"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set timestamp properties
        if 'created_at' in kwargs:
            self.created_at = kwargs['created_at']
        if 'updated_at' in kwargs:
            self.updated_at = kwargs['updated_at']
    
    @classmethod
    def find_by_codigo(cls, codigo_rota: str) -> Optional[Dict]:
        """Find rota by codigo"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("codigo_rota", codigo_rota).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding rota by codigo: {str(e)}")
    
    @classmethod
    def find_by_escola(cls, escola_id: str) -> List[Dict]:
        """Find rotas by escola"""
        return cls.find_all(filters={"escola_id": escola_id})
    
    @classmethod
    def find_by_monitor(cls, monitor_id: str) -> List[Dict]:
        """Find rotas by monitor"""
        return cls.find_all(filters={"monitor_id": monitor_id})
    
    @classmethod
    def find_active(cls) -> List[Dict]:
        """Find all active rotas"""
        return cls.find_all(filters={"status": "ATIVO"})
    
    @classmethod
    def get_with_details(cls, rota_id: str) -> Optional[Dict]:
        """Get rota with full details"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("""
                *,
                escolas (
                    id,
                    nome_escola,
                    endereco,
                    telefone
                ),
                veiculos (
                    id,
                    codigo_veiculo,
                    placa,
                    modelo,
                    capacidade_total,
                    cor
                ),
                usuarios (
                    id,
                    nome_completo,
                    celular,
                    email
                )
            """).eq("id", rota_id).execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting rota with details: {str(e)}")
    
    @classmethod
    def validate_rota_data(cls, data: Dict) -> Dict:
        """Validate rota data before create/update"""
        errors = {}
        
        # Required fields
        required_fields = ['codigo_rota', 'nome_rota', 'escola_id', 'veiculo_id', 'monitor_id', 'turno']
        for field in required_fields:
            if not data.get(field):
                errors[field] = f"{field} é obrigatório"
        
        # Validate codigo_rota uniqueness
        if 'codigo_rota' in data and data['codigo_rota']:
            existing = cls.find_by_codigo(data['codigo_rota'])
            if existing and existing.get('id') != data.get('id'):
                errors['codigo_rota'] = "Código da rota já existe"
        
        # Validate turno
        if 'turno' in data and data['turno'] not in ['MANHA', 'TARDE', 'NOITE']:
            errors['turno'] = "Turno deve ser MANHA, TARDE ou NOITE"
        
        # Validate status
        if 'status' in data and data['status'] not in ['ATIVO', 'INATIVO']:
            errors['status'] = "Status deve ser ATIVO ou INATIVO"
        
        # Validate vagas_totais
        if 'vagas_totais' in data:
            try:
                vagas = int(data['vagas_totais'])
                if vagas <= 0:
                    errors['vagas_totais'] = "Vagas totais deve ser maior que zero"
            except (ValueError, TypeError):
                errors['vagas_totais'] = "Vagas totais deve ser um número válido"
        
        # Validate foreign keys
        if 'escola_id' in data and data['escola_id']:
            from src.models.escola import Escola
            escola = Escola.find_by_id(data['escola_id'])
            if not escola:
                errors['escola_id'] = "Escola não encontrada"
        
        if 'veiculo_id' in data and data['veiculo_id']:
            from src.models.veiculo import Veiculo
            veiculo = Veiculo.find_by_id(data['veiculo_id'])
            if not veiculo:
                errors['veiculo_id'] = "Veículo não encontrado"
        
        if 'monitor_id' in data and data['monitor_id']:
            from src.models.usuario import Usuario
            monitor = Usuario.find_by_id(data['monitor_id'])
            if not monitor or monitor.get('tipo_usuario') != 'MONITOR':
                errors['monitor_id'] = "Monitor não encontrado"
        
        return errors
    
    @classmethod
    def create_with_validation(cls, data: Dict) -> Dict:
        """Create rota with validation"""
        errors = cls.validate_rota_data(data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Set default values
        if 'status' not in data:
            data['status'] = 'ATIVO'
        
        # Set vagas_totais from vehicle capacity if not provided
        if 'vagas_totais' not in data and data.get('veiculo_id'):
            from src.models.veiculo import Veiculo
            veiculo = Veiculo.find_by_id(data['veiculo_id'])
            if veiculo:
                data['vagas_totais'] = veiculo['capacidade_total']
        
        return cls.create(data)
    
    @classmethod
    def update_with_validation(cls, rota_id: str, data: Dict) -> Dict:
        """Update rota with validation"""
        # Get current data for validation
        current_data = cls.find_by_id(rota_id)
        if not current_data:
            raise ValueError("Rota não encontrada")
        
        # Merge data for validation
        validation_data = {**current_data, **data, 'id': rota_id}
        errors = cls.validate_rota_data(validation_data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        return cls.update(rota_id, data)
    
    @classmethod
    def change_status(cls, rota_id: str, new_status: str) -> Dict:
        """Change rota status"""
        if new_status not in ['ATIVO', 'INATIVO']:
            raise ValueError("Status deve ser ATIVO ou INATIVO")
        
        return cls.update(rota_id, {'status': new_status})
    
    @classmethod
    def get_capacity_info(cls, rota_id: str) -> Dict:
        """Get route capacity information"""
        try:
            rota = cls.find_by_id(rota_id)
            if not rota:
                raise ValueError("Rota não encontrada")
            
            # Count active students
            from src.models.aluno import Aluno
            active_students = Aluno.count({"rota_id": rota_id, "status": "ATIVO"})
            
            # Count companions
            companions_response = cls.get_supabase().table("alunos").select("nome_acompanhante").eq("rota_id", rota_id).eq("status", "ATIVO").execute()
            companions = len([r for r in companions_response.data if r.get('nome_acompanhante')])
            
            total_occupied = active_students + companions
            available = rota['vagas_totais'] - total_occupied
            
            return {
                'vagas_totais': rota['vagas_totais'],
                'alunos_ativos': active_students,
                'acompanhantes': companions,
                'ocupacao_total': total_occupied,
                'vagas_disponiveis': available,
                'percentual_ocupacao': round((total_occupied / rota['vagas_totais'] * 100) if rota['vagas_totais'] > 0 else 0, 2)
            }
            
        except Exception as e:
            raise Exception(f"Error getting route capacity info: {str(e)}")
    
    @classmethod
    def get_students_list(cls, rota_id: str) -> List[Dict]:
        """Get list of students in route"""
        try:
            from src.models.aluno import Aluno
            return Aluno.find_by_rota(rota_id, "ATIVO")
        except Exception as e:
            raise Exception(f"Error getting students list: {str(e)}")
    
    @classmethod
    def get_attendance_summary(cls, rota_id: str, date: Optional[str] = None) -> Dict:
        """Get attendance summary for route"""
        try:
            from datetime import date as dt
            
            target_date = date or dt.today().isoformat()
            
            # Get attendance records for the date
            frequencia_response = cls.get_supabase().table("frequencia").select("*").eq("rota_id", rota_id).eq("data_frequencia", target_date).execute()
            
            frequencia_records = frequencia_response.data or []
            
            # Count by status
            presentes = len([r for r in frequencia_records if r['status_frequencia'] == 'PRESENTE'])
            ausentes = len([r for r in frequencia_records if r['status_frequencia'] == 'AUSENTE'])
            
            # Get total active students
            from src.models.aluno import Aluno
            total_students = Aluno.count({"rota_id": rota_id, "status": "ATIVO"})
            
            return {
                'data': target_date,
                'total_alunos': total_students,
                'presentes': presentes,
                'ausentes': ausentes,
                'nao_registrado': total_students - (presentes + ausentes),
                'percentual_presenca': round((presentes / total_students * 100) if total_students > 0 else 0, 2)
            }
            
        except Exception as e:
            raise Exception(f"Error getting attendance summary: {str(e)}")


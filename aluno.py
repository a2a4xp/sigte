"""
Aluno model for SIG-TE
"""
from typing import Dict, List, Optional
import re
from datetime import date, datetime
from src.models.base import BaseModel, TimestampMixin

class Aluno(BaseModel, TimestampMixin):
    """Aluno model class"""
    
    table_name = "alunos"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set timestamp properties
        if 'created_at' in kwargs:
            self.created_at = kwargs['created_at']
        if 'updated_at' in kwargs:
            self.updated_at = kwargs['updated_at']
    
    @classmethod
    def find_by_cpf(cls, cpf: str) -> Optional[Dict]:
        """Find aluno by CPF"""
        try:
            # Remove non-digits from CPF
            cpf_digits = re.sub(r'\D', '', cpf)
            response = cls.get_supabase().table(cls.table_name).select("*").eq("cpf", cpf_digits).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding aluno by CPF: {str(e)}")
    
    @classmethod
    def find_by_ra(cls, ra_aluno: str) -> Optional[Dict]:
        """Find aluno by RA"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("ra_aluno", ra_aluno).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding aluno by RA: {str(e)}")
    
    @classmethod
    def find_by_rota(cls, rota_id: str, status: Optional[str] = None) -> List[Dict]:
        """Find alunos by rota"""
        filters = {"rota_id": rota_id}
        if status:
            filters["status"] = status
        
        return cls.find_all(filters=filters, order_by="nome_completo")
    
    @classmethod
    def find_active_by_rota(cls, rota_id: str) -> List[Dict]:
        """Find active alunos by rota"""
        return cls.find_by_rota(rota_id, "ATIVO")
    
    @classmethod
    def get_with_rota_info(cls, aluno_id: str) -> Optional[Dict]:
        """Get aluno with rota and escola information"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("""
                *,
                rotas (
                    id,
                    codigo_rota,
                    nome_rota,
                    turno,
                    vagas_totais,
                    escolas (
                        nome_escola,
                        endereco
                    ),
                    veiculos (
                        placa,
                        modelo,
                        capacidade_total
                    ),
                    usuarios (
                        nome_completo,
                        celular
                    )
                )
            """).eq("id", aluno_id).execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting aluno with rota info: {str(e)}")
    
    @classmethod
    def get_by_escola(cls, escola_id: str, status: Optional[str] = None) -> List[Dict]:
        """Get alunos by escola through rotas"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("""
                *,
                rotas!inner (
                    id,
                    codigo_rota,
                    nome_rota,
                    turno,
                    escola_id
                )
            """).eq("rotas.escola_id", escola_id)
            
            if status:
                query = query.eq("status", status)
            
            response = query.order("nome_completo").execute()
            return response.data
            
        except Exception as e:
            raise Exception(f"Error getting alunos by escola: {str(e)}")
    
    @classmethod
    def get_attendance_summary(cls, aluno_id: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict:
        """Get attendance summary for aluno"""
        try:
            # Build date filter
            query = cls.get_supabase().table("frequencia").select("*").eq("aluno_id", aluno_id)
            
            if start_date:
                query = query.gte("data_frequencia", start_date)
            if end_date:
                query = query.lte("data_frequencia", end_date)
            
            response = query.execute()
            frequencia_records = response.data
            
            # Calculate summary
            total_registros = len(frequencia_records)
            presencas = len([r for r in frequencia_records if r['status_frequencia'] == 'PRESENTE'])
            ausencias = total_registros - presencas
            
            return {
                'total_registros': total_registros,
                'presencas': presencas,
                'ausencias': ausencias,
                'percentual_presenca': round((presencas / total_registros * 100) if total_registros > 0 else 0, 2)
            }
            
        except Exception as e:
            raise Exception(f"Error getting attendance summary: {str(e)}")
    
    @classmethod
    def validate_cpf(cls, cpf: str) -> bool:
        """Validate CPF format and check digit"""
        if not cpf:
            return True  # CPF is optional
        
        # Remove non-digits
        cpf = re.sub(r'\D', '', cpf)
        
        # Check length
        if len(cpf) != 11:
            return False
        
        # Check if all digits are the same
        if cpf == cpf[0] * 11:
            return False
        
        # Validate check digits
        def calculate_digit(cpf_partial):
            sum_val = sum(int(cpf_partial[i]) * (len(cpf_partial) + 1 - i) for i in range(len(cpf_partial)))
            remainder = sum_val % 11
            return 0 if remainder < 2 else 11 - remainder
        
        # Check first digit
        if int(cpf[9]) != calculate_digit(cpf[:9]):
            return False
        
        # Check second digit
        if int(cpf[10]) != calculate_digit(cpf[:10]):
            return False
        
        return True
    
    @classmethod
    def validate_aluno_data(cls, data: Dict) -> Dict:
        """Validate aluno data before create/update"""
        errors = {}
        
        # Required fields
        required_fields = ['nome_completo', 'ra_aluno', 'rota_id', 'celular_responsavel']
        for field in required_fields:
            if not data.get(field):
                errors[field] = f"{field} é obrigatório"
        
        # Validate CPF if provided
        if 'cpf' in data and data['cpf']:
            cpf_digits = re.sub(r'\D', '', data['cpf'])
            if not cls.validate_cpf(cpf_digits):
                errors['cpf'] = "CPF inválido"
            else:
                # Check CPF uniqueness
                existing = cls.find_by_cpf(cpf_digits)
                if existing and existing.get('id') != data.get('id'):
                    errors['cpf'] = "CPF já está em uso"
        
        # Validate RA uniqueness
        if 'ra_aluno' in data and data['ra_aluno']:
            existing = cls.find_by_ra(data['ra_aluno'])
            if existing and existing.get('id') != data.get('id'):
                errors['ra_aluno'] = "RA já está em uso"
        
        # Validate celular format
        if 'celular_responsavel' in data and data['celular_responsavel']:
            celular_digits = re.sub(r'\D', '', data['celular_responsavel'])
            if len(celular_digits) < 10 or len(celular_digits) > 13:
                errors['celular_responsavel'] = "Celular deve ter entre 10 e 13 dígitos"
        
        # Validate status
        if 'status' in data and data['status'] not in ['ATIVO', 'INATIVO', 'TRANSFERIDO']:
            errors['status'] = "Status deve ser ATIVO, INATIVO ou TRANSFERIDO"
        
        # Validate rota_id
        if 'rota_id' in data and data['rota_id']:
            from src.models.rota import Rota
            rota = Rota.find_by_id(data['rota_id'])
            if not rota:
                errors['rota_id'] = "Rota não encontrada"
            else:
                # Check route capacity (only for new students or route changes)
                if not data.get('id') or (data.get('id') and 'rota_id' in data):
                    current_count = cls.count({"rota_id": data['rota_id'], "status": "ATIVO"})
                    # Subtract 1 if updating existing student in same route
                    if data.get('id'):
                        current_aluno = cls.find_by_id(data['id'])
                        if current_aluno and current_aluno.get('rota_id') == data['rota_id']:
                            current_count -= 1
                    
                    # Count companions
                    companions = 1 if data.get('nome_acompanhante') else 0
                    
                    if current_count + 1 + companions > rota['vagas_totais']:
                        errors['rota_id'] = "Capacidade da rota excedida"
        
        # Validate data_nascimento if provided
        if 'data_nascimento' in data and data['data_nascimento']:
            try:
                birth_date = datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date()
                if birth_date > date.today():
                    errors['data_nascimento'] = "Data de nascimento não pode ser futura"
            except ValueError:
                errors['data_nascimento'] = "Formato de data inválido (YYYY-MM-DD)"
        
        return errors
    
    @classmethod
    def create_with_validation(cls, data: Dict) -> Dict:
        """Create aluno with validation"""
        errors = cls.validate_aluno_data(data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Set default values
        if 'status' not in data:
            data['status'] = 'ATIVO'
        
        # Normalize CPF and celular
        if 'cpf' in data and data['cpf']:
            data['cpf'] = re.sub(r'\D', '', data['cpf'])
        
        if 'celular_responsavel' in data:
            data['celular_responsavel'] = re.sub(r'\D', '', data['celular_responsavel'])
        
        if 'contato_emergencia_telefone' in data and data['contato_emergencia_telefone']:
            data['contato_emergencia_telefone'] = re.sub(r'\D', '', data['contato_emergencia_telefone'])
        
        return cls.create(data)
    
    @classmethod
    def update_with_validation(cls, aluno_id: str, data: Dict) -> Dict:
        """Update aluno with validation"""
        # Get current data for validation
        current_data = cls.find_by_id(aluno_id)
        if not current_data:
            raise ValueError("Aluno não encontrado")
        
        # Merge data for validation
        validation_data = {**current_data, **data, 'id': aluno_id}
        errors = cls.validate_aluno_data(validation_data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Normalize CPF and celular if provided
        if 'cpf' in data and data['cpf']:
            data['cpf'] = re.sub(r'\D', '', data['cpf'])
        
        if 'celular_responsavel' in data:
            data['celular_responsavel'] = re.sub(r'\D', '', data['celular_responsavel'])
        
        if 'contato_emergencia_telefone' in data and data['contato_emergencia_telefone']:
            data['contato_emergencia_telefone'] = re.sub(r'\D', '', data['contato_emergencia_telefone'])
        
        return cls.update(aluno_id, data)
    
    @classmethod
    def transfer_to_route(cls, aluno_id: str, new_rota_id: str) -> Dict:
        """Transfer aluno to new route"""
        return cls.update_with_validation(aluno_id, {'rota_id': new_rota_id})
    
    @classmethod
    def change_status(cls, aluno_id: str, new_status: str) -> Dict:
        """Change aluno status"""
        if new_status not in ['ATIVO', 'INATIVO', 'TRANSFERIDO']:
            raise ValueError("Status deve ser ATIVO, INATIVO ou TRANSFERIDO")
        
        return cls.update(aluno_id, {'status': new_status})
    
    @classmethod
    def get_route_capacity_info(cls, rota_id: str) -> Dict:
        """Get route capacity information"""
        try:
            from src.models.rota import Rota
            rota = Rota.find_by_id(rota_id)
            if not rota:
                raise ValueError("Rota não encontrada")
            
            # Count active students
            active_students = cls.count({"rota_id": rota_id, "status": "ATIVO"})
            
            # Count companions
            companions_response = cls.get_supabase().table(cls.table_name).select("nome_acompanhante").eq("rota_id", rota_id).eq("status", "ATIVO").execute()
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


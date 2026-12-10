from flask import flash
from banco.auditoria import registrar_evento
from database import *
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select

def select_todos():
    setor_sql = select(Setor).order_by(Setor.id.asc())
    return db_session.execute(setor_sql).scalars().all()

def select_ativos():
    setor_sql = (
        select(Setor)
        .where(Setor.status_delete == 1)
        .order_by(Setor.id.asc())
    )
    return db_session.execute(setor_sql).scalars().all()

def select_excluidos():
    setor_sql = (
        select(Setor)
        .where(Setor.status_delete == 0)
        .order_by(Setor.id.asc())
    )
    return db_session.execute(setor_sql).scalars().all()

def select_id(setor_id):
    setor_sql = select(Setor).where(Setor.id == setor_id)
    setor = db_session.execute(setor_sql).scalar_one_or_none()
    return setor

def validar_setor(nome, descricao):
    # VALIDAÇÃO DE SETOR
    # Confere preenchimento e limites antes de cadastrar ou editar.
    if not nome:
        flash("Preencha o nome do setor", "error")
        return True
    if not descricao:
        flash("Preencha a descrição", "error")
        return True

    if len(nome) > 50:
        flash("O nome é muito longo", "error")
        return True
    if len(descricao) > 10000:
        flash("A descrição é muito longa", "error")
        return True

    return False

def salvar(nome, descricao, usuario_id=None):
    # PERSISTÊNCIA DE SETOR
    # Cria o setor ativo e registra a operação na auditoria.
    try:
        setor = Setor(nome=nome, descricao=descricao)
        db_session.add(setor)
        db_session.flush()
        registrar_evento(
            usuario_id,
            "setores",
            "criacao",
            setor.nome,
            setor.id,
            [
                ("Nome", "-", setor.nome),
                ("Descrição", "-", setor.descricao),
            ],
        )
        db_session.commit()
        flash("Setor cadastrado com sucesso", "success")
        return True  # CORREÇÃO 2: Retorna apenas True indicando que salvou no banco local
    except SQLAlchemyError as e:
        db_session.rollback()
        print(f"Erro de Banco (Setor): {e}")
        flash("Erro ao cadastrar setor no banco de dados", "error")
        return False
    except Exception as e:
        db_session.rollback()
        print(f"Erro Inesperado (Setor): {e}")
        flash("Erro inesperado", "error")
        return False

def select_quantidade_total():
    setores_sql = select(func.count(Setor.id)).where(Setor.status_delete == True)
    qtd_total = db_session.execute(setores_sql).scalar()
    return qtd_total
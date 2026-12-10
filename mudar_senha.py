from getpass import getpass
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from database import db_session, Usuario

try:
    email = input("E-mail: ").strip().lower()
    usuario = db_session.execute(
        select(Usuario).where(func.lower(Usuario.email) == email)
    ).scalar_one_or_none()

    print("Conta encontrada:", usuario is not None)

    if usuario:
        senha_atual = getpass("Senha que está tentando usar: ")
        print("Conta ativa:", bool(usuario.ativo))
        print("Senha confere como digitada:", usuario.check_password(senha_atual))
        print("Senha confere como o login processa:", usuario.check_password(senha_atual.strip()))

        deseja_alterar = input("\nDeseja cadastrar uma nova senha agora? (s/n): ").strip().lower()

        if deseja_alterar == "s":
            nova_senha = getpass("Nova senha: ")
            confirmacao = getpass("Confirme a nova senha: ")

            if not nova_senha:
                print("A senha não pode ficar vazia.")
            elif nova_senha != confirmacao:
                print("As senhas não coincidem.")
            else:
                try:
                    usuario.set_password(nova_senha)
                    db_session.commit()
                    print("Senha alterada. Os demais dados da conta não foram modificados.")
                except SQLAlchemyError:
                    db_session.rollback()
                    raise
finally:
    db_session.remove()

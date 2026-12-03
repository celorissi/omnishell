#!/usr/bin/env python3
import os
import sys
import json
import getpass
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")
USERS_DIR = os.path.join(BASE_DIR, "users")

def main():
    if not os.path.exists(USERS_FILE):
        print(f"[ERRO] Arquivo não encontrado: {USERS_FILE}")
        sys.exit(1)

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    except PermissionError:
        print("[ERRO] Permissão negada. Execute o script com sudo.")
        sys.exit(1)

    print("\n=== OmniShell — Gestão de Senha / Usuário ===")
    user_list = list(users.keys())
    for idx, uname in enumerate(user_list, start=1):
        info = users[uname]
        status = "Ativo" if info.get("active", True) else "Inativo"
        aprovado = "Aprovado" if info.get("approved", True) else "Pendente"
        print(f"  {idx}. {uname} ({status} | {aprovado})")

    escolha = input("\nDigite o número ou o nome do usuário: ").strip()
    is_new = False

    if escolha.isdigit():
        idx = int(escolha) - 1
        if 0 <= idx < len(user_list):
            target_user = user_list[idx]
        else:
            print("[ERRO] Número inválido.")
            sys.exit(1)
    elif escolha in users:
        target_user = escolha
    elif escolha:
        criar = input(f"Usuário '{escolha}' não existe. Deseja criá-lo agora? [s/N]: ").strip().lower()
        if criar != "s":
            sys.exit(0)
        target_user = escolha
        is_new = True
    else:
        print("[ERRO] Entrada vazia.")
        sys.exit(1)

    nova_senha = getpass.getpass(f"Nova senha para '{target_user}': ").strip()
    if not nova_senha:
        print("[ERRO] A senha não pode ser vazia.")
        sys.exit(1)

    confirma_senha = getpass.getpass("Confirme a nova senha: ").strip()
    if nova_senha != confirma_senha:
        print("[ERRO] As senhas não coincidem.")
        sys.exit(1)

    forcar = input("Forçar troca de senha no próximo login? [s/N]: ").strip().lower() == "s"

    if is_new:
        users[target_user] = {
            "password": generate_password_hash(nova_senha),
            "idle_timeout": 5,
            "must_change_password": forcar,
            "approved": True,
            "active": True
        }
        os.makedirs(os.path.join(USERS_DIR, target_user), exist_ok=True)
    else:
        users[target_user]["password"] = generate_password_hash(nova_senha)
        users[target_user]["must_change_password"] = forcar
        users[target_user]["active"] = True
        users[target_user]["approved"] = True

    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

    acao = "criado" if is_new else "atualizado"
    print(f"\n[OK] Usuário '{target_user}' {acao} com sucesso!")

if __name__ == "__main__":
    main()

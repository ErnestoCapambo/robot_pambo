from app.services.command_service import handle_command


def _help_text() -> str:
    return (
        "🤖 Posso ajudar-te com:\n"
        "• Abrir apps (Chrome, Notepad, VS Code...)\n"
        "• Pesquisar no Google ou YouTube\n"
        "• Ver hora, data, bateria, RAM, CPU, disco\n"
        "• Controlar volume (aumentar, diminuir, silenciar)\n"
        "• Tirar screenshots\n"
        "• Gerir ficheiros (listar, criar, apagar pastas)\n"
        "• Bloquear, desligar ou reiniciar o PC\n"
        "• Ver área de transferência"
    )


def handle_chat(message: str) -> dict:
    msg_lower = message.lower().strip()

    # Saudações rápidas
    greetings = {
        "bom dia":   "Bom dia! Pronto para ajudar.",
        "boa tarde": "Boa tarde! Como posso ajudar?",
        "boa noite": "Boa noite! Em que posso ser útil?",
        "olá":       "Olá! Como posso ajudar?",
        "ola":       "Olá! Como posso ajudar?",
        "oi":        "Oi! Em que posso ser útil?",
    }
    for key, resp in greetings.items():
        if msg_lower.startswith(key):
            return {"response": resp}

    # Identidade / ajuda
    if any(w in msg_lower for w in ["quem és", "quem é você", "quem es", "o que és", "o que es"]):
        return {
            "response": (
                "Sou o Pambo, o teu assistente pessoal offline 🤖\n"
                "Posso abrir apps, controlar o sistema, pesquisar na web, "
                "gerir ficheiros e muito mais.\nDiz \"ajuda\" para ver tudo."
            )
        }

    if any(w in msg_lower for w in ["ajuda", "help", "o que podes", "o que você faz", "o que fazes"]):
        return {"response": _help_text()}

    # Tentar executar comando do sistema
    command_result = handle_command(message)
    if command_result:
        return {"response": command_result}

    # Fallback
    return {
        "response": (
            f'Não sei executar isso: "{message}".\n'
            'Diz "ajuda" para ver o que consigo fazer.'
        )
    }

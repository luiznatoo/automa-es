import socket
import ssl
import dns.resolver
import requests
import whois
import json
import subprocess
from datetime import datetime
from colorama import Fore, Style, init


print("""
      
██████╗  ██████╗ ███╗   ███╗ █████╗ ██╗███╗   ██╗
██╔══██╗██╔═══██╗████╗ ████║██╔══██╗██║████╗  ██║
██║  ██║██║   ██║██╔████╔██║███████║██║██╔██╗ ██║
██║  ██║██║   ██║██║╚██╔╝██║██╔══██║██║██║╚██╗██║
██████╔╝╚██████╔╝██║ ╚═╝ ██║██║  ██║██║██║ ╚████║
╚═════╝  ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝

╔══════════════════════════════════════════════════╗
║        DOMAIN TROUBLESHOOTING COMMAND v1.0       ║
║        SOC • NOC • INFRASTRUCTURE ANALYSIS       ║
╚══════════════════════════════════════════════════╝
      
""")


init(autoreset=True)


# ===============================
# UTILIDADES
# ===============================

def linha():
    print(Fore.GREEN + "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")


def status_ok(texto):
    print(Fore.GREEN + "[OK] " + texto)


def status_fail(texto):
    print(Fore.RED + "[FAIL] " + texto)


def status_info(texto):
    print(Fore.CYAN + "[INFO] " + texto)


# ===============================
# DNS
# ===============================

def consultar_dns(dominio):
    registros = {}

    tipos = ["A", "AAAA", "MX", "NS", "TXT", "SOA"]

    for tipo in tipos:
        try:
            respostas = dns.resolver.resolve(dominio, tipo)
            registros[tipo] = [r.to_text() for r in respostas]
        except:
            registros[tipo] = []

    return registros


# ===============================
# PORTAS
# ===============================

def testar_porta(host, porta):
    try:
        sock = socket.create_connection((host, porta), timeout=3)
        sock.close()
        return True
    except:
        return False


# ===============================
# SSL
# ===============================

def verificar_ssl(dominio):
    try:
        contexto = ssl.create_default_context()
        with socket.create_connection((dominio, 443), timeout=5) as sock:
            with contexto.wrap_socket(sock, server_hostname=dominio) as ssock:
                cert = ssock.getpeercert()
                return {
                    "emitido_para": cert["subject"],
                    "emitido_por": cert["issuer"],
                    "valido_ate": cert["notAfter"]
                }
    except Exception as e:
        return {"erro": str(e)}


# ===============================
# HTTP
# ===============================

def testar_http(dominio):
    try:
        inicio = datetime.now()
        resposta = requests.get(f"https://{dominio}", timeout=5)
        tempo = (datetime.now() - inicio).total_seconds()

        return {
            "status": resposta.status_code,
            "tempo_resposta": tempo,
            "server": resposta.headers.get("Server", "Desconhecido")
        }
    except Exception as e:
        return {"erro": str(e)}


# ===============================
# PING
# ===============================

def testar_ping(dominio):
    try:
        resultado = subprocess.run(
            ["ping", "-c", "3", dominio],
            capture_output=True,
            text=True
        )
        return resultado.stdout
    except:
        return "Erro ao executar ping"


# ===============================
# WHOIS
# ===============================

def consultar_whois(dominio):
    try:
        info = whois.whois(dominio)
        return {
            "registrador": info.registrar,
            "criacao": str(info.creation_date),
            "expiracao": str(info.expiration_date)
        }
    except:
        return {"erro": "Não foi possível consultar WHOIS"}


# ===============================
# RELATÓRIO
# ===============================

def gerar_relatorio(dominio):
    linha()
    print(Fore.YELLOW + f"🛰 DOMAIN RECON REPORT - {dominio}")
    linha()

    dns_info = consultar_dns(dominio)
    http_info = testar_http(dominio)
    ssl_info = verificar_ssl(dominio)
    whois_info = consultar_whois(dominio)

    ip = socket.gethostbyname(dominio)

    # DNS
    status_info("DNS Records:")
    for tipo, valores in dns_info.items():
        if valores:
            status_ok(f"{tipo}: {valores}")
        else:
            status_fail(f"{tipo}: Não encontrado")

    linha()

    # Portas
    status_info("Port Scan:")
    for porta in [80, 443]:
        if testar_porta(dominio, porta):
            status_ok(f"Porta {porta} aberta")
        else:
            status_fail(f"Porta {porta} fechada")

    linha()

    # HTTP
    status_info("HTTP Analysis:")
    print(http_info)

    linha()

    # SSL
    status_info("SSL Analysis:")
    print(ssl_info)

    linha()

    # WHOIS
    status_info("WHOIS:")
    print(whois_info)

    linha()

    # Salvar JSON
    relatorio = {
        "dominio": dominio,
        "dns": dns_info,
        "http": http_info,
        "ssl": ssl_info,
        "whois": whois_info
    }

    with open(f"{dominio}_report.json", "w") as f:
        json.dump(relatorio, f, indent=4)

    status_ok("Relatório salvo em JSON.")


if __name__ == "__main__":
    dominio = input("Digite o domínio: ")
    gerar_relatorio(dominio)








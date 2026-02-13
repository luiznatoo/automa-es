import socket
import ssl
import dns.resolver
import subprocess
import requests
from datetime import datetime


def resolver_dns(dominio):
    resultados = {}

    try:
        respostas_a = dns.resolver.resolve(dominio, 'A')
        resultados["A"] = [r.to_text() for r in respostas_a]
    except:
        resultados["A"] = "Erro ao resolver A"

    try:
        respostas_mx = dns.resolver.resolve(dominio, 'MX')
        resultados["MX"] = [r.exchange.to_text() for r in respostas_mx]
    except:
        resultados["MX"] = "Erro ao resolver MX"

    try:
        respostas_ns = dns.resolver.resolve(dominio, 'NS')
        resultados["NS"] = [r.to_text() for r in respostas_ns]
    except:
        resultados["NS"] = "Erro ao resolver NS"

    return resultados


def testar_ping(dominio):
    try:
        resultado = subprocess.run(
            ["ping", "-c", "4", dominio],
            capture_output=True,
            text=True
        )
        return resultado.stdout
    except Exception as e:
        return str(e)


def testar_porta(host, porta):
    try:
        sock = socket.create_connection((host, porta), timeout=5)
        sock.close()
        return "Aberta"
    except:
        return "Fechada"


def verificar_ssl(dominio):
    try:
        contexto = ssl.create_default_context()
        with socket.create_connection((dominio, 443)) as sock:
            with contexto.wrap_socket(sock, server_hostname=dominio) as ssock:
                cert = ssock.getpeercert()
                validade = cert['notAfter']
                return f"Válido até {validade}"
    except Exception as e:
        return f"Erro SSL: {str(e)}"


def testar_http(dominio):
    try:
        inicio = datetime.now()
        resposta = requests.get(f"https://{dominio}", timeout=5)
        tempo = (datetime.now() - inicio).total_seconds()
        return {
            "status_code": resposta.status_code,
            "tempo_resposta": tempo
        }
    except Exception as e:
        return str(e)


def gerar_relatorio(dominio):
    print(f"\n🔎 Iniciando troubleshooting para {dominio}\n")

    dns_info = resolver_dns(dominio)
    ping_info = testar_ping(dominio)
    porta_80 = testar_porta(dominio, 80)
    porta_443 = testar_porta(dominio, 443)
    ssl_info = verificar_ssl(dominio)
    http_info = testar_http(dominio)

    relatorio = {
        "dominio": dominio,
        "dns": dns_info,
        "porta_80": porta_80,
        "porta_443": porta_443,
        "ssl": ssl_info,
        "http": http_info,
        "ping": ping_info
    }

    return relatorio


if __name__ == "__main__":
    dominio = input("Digite o domínio: ")
    resultado = gerar_relatorio(dominio)

    print("\n📄 RELATÓRIO FINAL\n")
    for chave, valor in resultado.items():
        print(f"{chave}: {valor}\n")

import dns.resolver
import socket

print("""
███████╗███╗   ███╗ █████╗ ██╗██╗     
██╔════╝████╗ ████║██╔══██╗██║██║     
█████╗  ██╔████╔██║███████║██║██║     
██╔══╝  ██║╚██╔╝██║██╔══██║██║██║     
███████╗██║ ╚═╝ ██║██║  ██║██║███████╗
╚══════╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚══════╝
""")

print("""
╔══════════════════════════════════════════════╗
║        📧 EMAIL TROUBLESHOOTING TOOL         ║
║              Network Automation              ║
╚══════════════════════════════════════════════╝
""")

def consultar_mx(dominio):
    try:
        respostas = dns.resolver.resolve(dominio, 'MX')
        return [r.exchange.to_text() for r in respostas]
    except:
        return "Erro ao consultar MX"


def consultar_txt(dominio):
    try:
        respostas = dns.resolver.resolve(dominio, 'TXT')
        return [r.to_text() for r in respostas]
    except:
        return []


def verificar_spf(dominio):
    registros = consultar_txt(dominio)
    for registro in registros:
        if "v=spf1" in registro:
            return registro
    return "SPF não encontrado"


def verificar_dmarc(dominio):
    try:
        respostas = dns.resolver.resolve(f"_dmarc.{dominio}", 'TXT')
        return [r.to_text() for r in respostas]
    except:
        return "DMARC não encontrado"


def verificar_dkim(dominio):
    try:
        respostas = dns.resolver.resolve(f"default._domainkey.{dominio}", 'TXT')
        return [r.to_text() for r in respostas]
    except:
        return "DKIM não encontrado (ou seletor diferente)"


def testar_porta(host, porta):
    try:
        sock = socket.create_connection((host, porta), timeout=5)
        sock.close()
        return "Aberta"
    except:
        return "Fechada"


def consultar_blacklist(ip):
    blacklists = [
        "zen.spamhaus.org",
        "bl.spamcop.net",
        "b.barracudacentral.org"
    ]

    listado = []

    ip_reverso = ".".join(reversed(ip.split(".")))

    for bl in blacklists:
        try:
            dns.resolver.resolve(f"{ip_reverso}.{bl}", "A")
            listado.append(bl)
        except:
            pass

    if listado:
        return f"IP listado em: {listado}"
    else:
        return "IP não listado nas principais DNSBL"


def obter_ip(dominio):
    try:
        return socket.gethostbyname(dominio)
    except:
        return None


def troubleshooting_email(dominio):
    print(f"\n🔎 Iniciando análise de e-mail para {dominio}\n")

    mx = consultar_mx(dominio)
    spf = verificar_spf(dominio)
    dmarc = verificar_dmarc(dominio)
    dkim = verificar_dkim(dominio)

    ip = obter_ip(dominio)

    if ip:
        porta_25 = testar_porta(dominio, 25)
        porta_465 = testar_porta(dominio, 465)
        porta_587 = testar_porta(dominio, 587)
        blacklist = consultar_blacklist(ip)
    else:
        porta_25 = porta_465 = porta_587 = blacklist = "Não foi possível testar"

    print("📌 MX:", mx)
    print("📌 SPF:", spf)
    print("📌 DMARC:", dmarc)
    print("📌 DKIM:", dkim)
    print("📌 IP:", ip)
    print("📌 Porta 25:", porta_25)
    print("📌 Porta 465:", porta_465)
    print("📌 Porta 587:", porta_587)
    print("📌 Blacklist:", blacklist)


if __name__ == "__main__":
    dominio = input("Digite o domínio: ")
    troubleshooting_email(dominio)

import html
import socket
from pathlib import Path
from urllib.parse import parse_qs, unquote


SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8080
BASE_DIR = Path(__file__).resolve().parent
MAX_BODY_SIZE = 8192

carrinho = []


def criar_resposta(status, content_type="text/html; charset=utf-8", body=b"", headers=None):
    linhas = [f"HTTP/1.1 {status}"]
    if content_type:
        linhas.append(f"Content-Type: {content_type}")
    if headers:
        for nome, valor in headers.items():
            linhas.append(f"{nome}: {valor}")
    linhas.append(f"Content-Length: {len(body)}")
    linhas.append("")
    linhas.append("")
    return "\r\n".join(linhas).encode("utf-8") + body


def redirecionar(destino):
    return criar_resposta("302 Found", content_type=None, headers={"Location": destino})


def erro(status, mensagem):
    body = f"<h1>{html.escape(mensagem)}</h1>".encode("utf-8")
    return criar_resposta(status, body=body)


def caminho_seguro(filename):
    if filename == "/":
        filename = "/index.html"

    caminho_relativo = unquote(filename).lstrip("/")
    caminho = (BASE_DIR / caminho_relativo).resolve()

    if caminho != BASE_DIR and BASE_DIR not in caminho.parents:
        return None

    return caminho


def ler_arquivo(filename):
    caminho = caminho_seguro(filename)
    if caminho is None or not caminho.is_file():
        return erro("404 Not Found", "ERROR 404! File Not Found!")

    sufixo = caminho.suffix.lower()
    if sufixo == ".html":
        content_type = "text/html; charset=utf-8"
        body = caminho.read_text(encoding="utf-8").encode("utf-8")
    elif sufixo == ".css":
        content_type = "text/css; charset=utf-8"
        body = caminho.read_text(encoding="utf-8").encode("utf-8")
    elif sufixo in (".jpeg", ".jpg"):
        content_type = "image/jpeg"
        body = caminho.read_bytes()
    else:
        return erro("403 Forbidden", "Tipo de arquivo nao permitido")

    return criar_resposta("200 OK", content_type=content_type, body=body)


def ler_body(client_connection, headers, body_inicial):
    content_length = 0

    for linha in headers:
        if linha.lower().startswith("content-length:"):
            content_length = int(linha.split(":", 1)[1].strip())
            break

    if content_length > MAX_BODY_SIZE:
        raise ValueError("Formulario muito grande")

    body_bytes = body_inicial.encode("utf-8")
    while len(body_bytes) < content_length:
        trecho = client_connection.recv(4096)
        if not trecho:
            break
        body_bytes += trecho

    return body_bytes[:content_length].decode("utf-8", errors="ignore")


def obter_item(dados):
    if "produto" not in dados or "preco" not in dados or "quantidade" not in dados:
        raise ValueError("Erro no formulario enviado")

    produto = dados["produto"][0].strip()
    preco = float(dados["preco"][0])
    quantidade = int(dados["quantidade"][0])

    if not produto or len(produto) > 100:
        raise ValueError("Produto invalido")
    if preco < 0:
        raise ValueError("Preco invalido")
    if quantidade < 1 or quantidade > 99:
        raise ValueError("Quantidade invalida")

    return {
        "produto": produto,
        "preco": preco,
        "quantidade": quantidade,
    }


def tratar_post(filename, client_connection, headers, body_inicial):
    global carrinho

    try:
        body = ler_body(client_connection, headers, body_inicial)
        dados = parse_qs(body)
    except ValueError as exc:
        return erro("400 Bad Request", str(exc))

    if filename == "/remover":
        if "produto" not in dados:
            return erro("400 Bad Request", "Produto nao informado para remover")

        remove_produto = dados["produto"][0]
        carrinho = [item for item in carrinho if item["produto"] != remove_produto]
        return redirecionar("/carrinho.html")

    try:
        item = obter_item(dados)
    except ValueError as exc:
        return erro("400 Bad Request", str(exc))

    for produto_existente in carrinho:
        if produto_existente["produto"] == item["produto"]:
            produto_existente["quantidade"] += item["quantidade"]
            break
    else:
        carrinho.append(item)

    return redirecionar("/catalogo.html")


def renderizar_carrinho():
    itens_html = ""
    total = 0

    for item in carrinho:
        produto = html.escape(item["produto"])
        produto_attr = html.escape(item["produto"], quote=True)
        subtotal = item["preco"] * item["quantidade"]
        total += subtotal

        itens_html += f"""
        <div class="item-carrinho">
            <h3>{produto}</h3>
            <p><strong>Preco unitario:</strong> R$ {item['preco']:.2f}</p>
            <p><strong>Quantidade:</strong> {item['quantidade']}</p>
            <p><strong>Subtotal:</strong> R$ {subtotal:.2f}</p>

            <form action="/remover" method="POST">
                <input type="hidden" name="produto" value="{produto_attr}">
                <button type="submit" class="botao-remover">Remover</button>
            </form>
        </div>
        """

    if itens_html == "":
        itens_html = '<p class="vazio-carrinho">Seu carrinho esta vazio.</p>'

    content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Carrinho</title>
        <link rel="stylesheet" href="style.css">
    </head>

    <body>
        <header>
            <h1>Loja</h1>
            <nav>
                <ul>
                    <li><a href="index.html">Inicio</a></li>
                    <li><a href="catalogo.html">Catalogo</a></li>
                    <li><a href="carrinho.html">Carrinho</a></li>
                </ul>
            </nav>
        </header>

        <main>
            <h2>Seu carrinho</h2>

            <div class="lista-carrinho">
                {itens_html}
            </div>

            <div class="total-carrinho">
                <h3>Total: R$ {total:.2f}</h3>
            </div>
        </main>
    </body>
    </html>
    """.encode("utf-8")

    return criar_resposta("200 OK", body=content)


def tratar_get(filename):
    if filename == "/carrinho.html":
        return renderizar_carrinho()

    return ler_arquivo(filename)


server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((SERVER_HOST, SERVER_PORT))
server_socket.listen(5)

print(f"Servidor escutando em http://{SERVER_HOST}:{SERVER_PORT}")

try:
    while True:
        client_connection, client_address = server_socket.accept()

        try:
            request_bytes = client_connection.recv(4096)
            if not request_bytes:
                continue

            request = request_bytes.decode("utf-8", errors="ignore")
            partes_request = request.split("\r\n\r\n", 1)
            cabecalho = partes_request[0]
            body_inicial = partes_request[1] if len(partes_request) > 1 else ""

            headers = cabecalho.split("\r\n")
            primeira_linha = headers[0].split()
            if len(primeira_linha) < 2:
                response = erro("400 Bad Request", "Requisicao invalida")
            else:
                metodo = primeira_linha[0]
                filename = primeira_linha[1]
                print(f"{client_address[0]} {metodo} {filename}")

                if metodo == "POST":
                    response = tratar_post(filename, client_connection, headers, body_inicial)
                elif metodo == "GET":
                    response = tratar_get(filename)
                else:
                    response = erro("405 Method Not Allowed", "Metodo invalido")

            client_connection.sendall(response)
        finally:
            client_connection.close()
finally:
    server_socket.close()

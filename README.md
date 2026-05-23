# Servidor HTTP em Python - Lojinha Online

Este projeto consiste em um servidor HTTP implementado manualmente em Python, utilizando a biblioteca `socket`, sem o uso de frameworks como Flask ou Django.

O objetivo do trabalho foi entender, na pratica, como um servidor web recebe requisicoes HTTP, interpreta metodos como `GET` e `POST`, envia arquivos estaticos e gera respostas para o navegador.

Além do servidor, foi desenvolvido um pequeno site de lojinha online, usado para testar as funcionalidades implementadas.

## Objetivo do projeto

O projeto foi desenvolvido para praticar conceitos de Redes de Computadores, principalmente relacionados a camada de aplicacao e ao funcionamento do protocolo HTTP.

A ideia principal foi criar um servidor capaz de:

- escutar conexoes TCP;
- receber requisicoes HTTP;
- interpretar metodos HTTP;
- servir paginas HTML, arquivos CSS e imagens;
- receber dados de formularios;
- criar um carrinho de compras simples;
- gerar respostas HTTP manualmente.

## Tecnologias utilizadas

- Python 3
- Socket TCP
- HTML
- CSS
- HTTP
- Formularios HTML
- Arquivos estaticos

## Como o servidor funciona

O servidor foi implementado em Python usando a biblioteca `socket`.

Ele cria um socket TCP, associa esse socket a um endereco local e a uma porta, e fica escutando conexoes vindas do navegador.

```python
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((SERVER_HOST, SERVER_PORT))
server_socket.listen(5)
```

Quando uma requisicao chega, o servidor:

1. aceita a conexao;
2. le os dados enviados pelo cliente;
3. decodifica a requisicao HTTP;
4. identifica o metodo usado, como `GET` ou `POST`;
5. decide qual resposta enviar;
6. envia a resposta HTTP;
7. fecha a conexao.

## Metodos HTTP implementados

### GET

O metodo `GET` foi usado para entregar arquivos ao navegador.

Com ele, o servidor consegue servir:

- paginas `.html`;
- arquivos `.css`;
- imagens `.jpg` e `.jpeg`;
- a pagina dinamica do carrinho.

Exemplos de paginas servidas:

- `index.html`
- `catalogo.html`
- `carrinho.html`

A pagina `carrinho.html` nao existe como arquivo fixo no projeto. Ela e gerada dinamicamente pelo proprio servidor, de acordo com os produtos adicionados ao carrinho.

### POST

O metodo `POST` foi usado para receber dados enviados pelos formularios do site.

Ele foi utilizado em duas situacoes principais:

1. adicionar produtos ao carrinho;
2. remover produtos do carrinho.

Quando o usuario escolhe um produto no catalogo e clica em **Adicionar ao carrinho**, o navegador envia uma requisicao `POST` para o servidor com os dados do produto.

O servidor le esses dados, interpreta o corpo da requisicao e atualiza o carrinho.

## Funcionamento do carrinho

O carrinho e armazenado em memoria, dentro de uma lista Python chamada `carrinho`.

```python
carrinho = []
```

Cada produto dentro do carrinho e armazenado como um dicionario, contendo:

```python
{
    "produto": "Arroz 5kg",
    "preco": 24.30,
    "quantidade": 1
}
```

Ou seja, a estrutura usada e:

- uma lista para armazenar todos os itens;
- um dicionario para representar cada produto.

Como o carrinho fica salvo apenas em memoria, os dados sao perdidos quando o servidor e reiniciado.

## Produtos disponiveis no catalogo

O site possui um catalogo simples com produtos de exemplo:

- Arroz 5kg
- Feijao 1kg
- Detergente 500ml
- Kit Aparelho de barbear

Cada produto possui:

- nome;
- imagem;
- preco;
- campo para selecionar quantidade;
- botao para adicionar ao carrinho.

## Funcionalidades implementadas

- servidor HTTP feito manualmente com `socket`;
- suporte ao metodo `GET`;
- suporte ao metodo `POST`;
- leitura de arquivos HTML;
- leitura de arquivos CSS;
- leitura de imagens JPG/JPEG em modo binario;
- interpretacao de formularios HTML;
- carrinho de compras em memoria;
- soma automatica de quantidades para produtos repetidos;
- calculo de subtotal por produto;
- calculo do total da compra;
- remocao de produtos do carrinho;
- redirecionamento usando resposta `302 Found`;
- tratamento de erros basicos;
- validacao simples dos dados recebidos por `POST`;
- bloqueio de acesso a arquivos fora da pasta do projeto.

## Headers HTTP utilizados

O servidor interpreta e envia alguns headers HTTP importantes.

### Content-Length

Usado nas requisicoes `POST` para saber quantos bytes existem no corpo da mensagem.

```http
Content-Length: 32
```

Esse header e importante porque, em alguns casos, o corpo da requisicao pode nao chegar inteiro no primeiro `recv()`.

### Content-Type

Usado nas respostas do servidor para informar ao navegador o tipo de conteudo enviado.

Exemplos:

```http
Content-Type: text/html; charset=utf-8
Content-Type: text/css; charset=utf-8
Content-Type: image/jpeg
```

### Location

Usado para redirecionamento apos uma acao do usuario.

Exemplo:

```http
HTTP/1.1 302 Found
Location: /catalogo.html
```

Esse redirecionamento acontece, por exemplo, depois de adicionar um produto ao carrinho.

## Como o servidor decide qual arquivo entregar

O servidor le o caminho solicitado na primeira linha da requisicao HTTP.

Exemplo:

```http
GET /catalogo.html HTTP/1.1
```

A partir disso, ele verifica o nome do arquivo pedido.

Se o usuario acessar `/`, o servidor entrega a pagina inicial:

```python
if filename == "/":
    filename = "/index.html"
```

Depois, o servidor verifica a extensao do arquivo:

- se terminar com `.html`, envia como HTML;
- se terminar com `.css`, envia como CSS;
- se terminar com `.jpg` ou `.jpeg`, envia como imagem;
- se for `/carrinho.html`, gera a pagina dinamicamente.

## Tratamento de erros

O servidor implementa alguns tratamentos de erro basicos.

### 404 Not Found

Retornado quando o arquivo solicitado nao existe.

```http
HTTP/1.1 404 Not Found
```

### 400 Bad Request

Retornado quando uma requisicao `POST` nao possui os dados esperados, como produto, preco ou quantidade.

```http
HTTP/1.1 400 Bad Request
```

### 403 Forbidden

Retornado quando a requisicao tenta acessar um tipo de arquivo nao permitido ou sair da pasta do projeto.

```http
HTTP/1.1 403 Forbidden
```

### 405 Method Not Allowed

Retornado quando o servidor recebe um metodo HTTP diferente dos metodos implementados.

```http
HTTP/1.1 405 Method Not Allowed
```

## Concorrencia

O servidor funciona de forma sequencial.

Isso significa que ele atende uma conexao por vez.

O comando abaixo permite que algumas conexoes fiquem aguardando na fila do sistema operacional:

```python
server_socket.listen(5)
```

Porem, o projeto nao implementa concorrencia real com:

- threads;
- processos;
- async/await.

Portanto, o foco do trabalho foi entender o funcionamento basico do HTTP e dos sockets TCP.

## Testes realizados

O servidor foi testado manualmente pelo navegador e tambem por requisicoes HTTP locais.

Foram testadas as seguintes acoes:

- acessar a pagina inicial;
- abrir o catalogo;
- carregar imagens e CSS;
- adicionar produtos ao carrinho;
- adicionar mais de uma unidade do mesmo produto;
- visualizar subtotal e total;
- remover produtos do carrinho;
- acessar paginas inexistentes para testar erro 404;
- bloquear tentativa de acessar arquivos fora da pasta do projeto.

## Como executar o projeto

### 1. Clone o repositorio

```bash
git clone https://github.com/GiomoLeme/projeto-redes.git
```

### 2. Entre na pasta do servidor

```bash
cd projeto-redes/paginas
```

### 3. Execute o servidor

```bash
python server.py
```

Em alguns sistemas, o comando pode ser:

```bash
python3 server.py
```

### 4. Acesse no navegador

```text
http://127.0.0.1:8080
```

## Estrutura do projeto

```text
.
├── .gitignore
├── README.md
└── paginas
    ├── aparelho.jpeg
    ├── arroz.jpeg
    ├── catalogo.html
    ├── detergente.jpeg
    ├── feijao.jpg
    ├── index.html
    ├── server.py
    └── style.css
```

## Arquitetura do projeto

A arquitetura do projeto e simples e dividida em tres partes principais.

### 1. Servidor Python

Responsavel por:

- criar o socket TCP;
- receber requisicoes HTTP;
- interpretar metodos e rotas;
- servir arquivos;
- processar formularios;
- gerar respostas HTTP.

### 2. Arquivos estaticos

Compostos por:

- paginas HTML;
- arquivo CSS;
- imagens dos produtos.

Esses arquivos sao enviados ao navegador quando solicitados por `GET`.

### 3. Carrinho em memoria

O carrinho e mantido dentro do proprio servidor, em uma lista Python.

Ele existe apenas enquanto o servidor esta rodando.

## Conceitos de redes aplicados

Este projeto aplica, na pratica, varios conceitos importantes de Redes de Computadores:

- comunicacao cliente-servidor;
- sockets TCP;
- protocolo HTTP;
- metodos HTTP;
- requisicao e resposta;
- headers HTTP;
- corpo da requisicao;
- parsing de mensagens;
- servidor web;
- arquivos estaticos;
- respostas de erro HTTP;
- redirecionamento HTTP.

## Status do projeto

Projeto funcional para fins academicos.

Funcionalidades principais implementadas:

- [x] Servidor HTTP com socket
- [x] Metodo GET
- [x] Metodo POST
- [x] Pagina inicial
- [x] Catalogo de produtos
- [x] Carrinho de compras
- [x] Remocao de produtos
- [x] Arquivos HTML e CSS
- [x] Imagens dos produtos
- [x] Tratamento basico de erros
- [x] README explicativo

## Possiveis melhorias futuras

Algumas melhorias que poderiam ser feitas em versoes futuras:

- implementar concorrencia com threads;
- salvar o carrinho em arquivo ou banco de dados;
- criar sistema de login;
- separar melhor as rotas do servidor;
- adicionar suporte a mais tipos de arquivo;
- melhorar o tratamento de requisicoes malformadas;
- implementar pagina de finalizacao de compra;
- adicionar testes automatizados com `curl`, Postman ou `pytest`.

## Autor

Projeto desenvolvido por **Eduardo Giomo Leme** como trabalho academico da disciplina de Redes de Computadores.

## Licenca

Este projeto foi desenvolvido para fins educacionais.

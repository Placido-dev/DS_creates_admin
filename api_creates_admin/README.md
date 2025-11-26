# Automação Creates Administrators - lógica

## 1. Carrega configurações

O script lê variáveis do arquivo `.env`, como o e-mail do usuário, o
subdomínio da organização e os tokens para acessar a API.

## 2. Busca o usuário no banco

Ele consulta o banco de dados para encontrar o **user_id** que
corresponde ao e-mail informado. Esse será o usuário que virará admin.

## 3. Busca os clusters da organização

Usando o subdomínio, o script identifica qual é a organização e recupera
todos os **clusters ativos** dessa org.

## 4. Gera um CSV com os clusters

Por organização, ele gera um arquivo CSV contendo `organization_id` e
`cluster_id` de cada cluster encontrado, apenas para registro.

## 5. Prepara autenticação da API

Com os tokens carregados do `.env`, ele monta os headers necessários
para fazer chamadas autenticadas à API da DreamShaper.

## 6. Monta o payload para adicionar admin

Ele constrói o objeto JSON que será enviado para a API, informando: - o
ID do usuário, - a configuração `is_tutor = false`.

## 7. Runner: adiciona o admin em todos os clusters

O script percorre cada cluster encontrado e para cada um faz: - pega o
`organization_id`, - pega o `cluster_id`, - envia um request do tipo POST
para a API adicionando aquele usuário como administrador da cluster.

## 8. Finalização

Depois de completar todas as requisições da API, o script fecha a
conexão com o banco e encerra sua execução.

------------------------------------------------------------------------

### **Resumo direto**

O script descobre quem é o usuário pelo e-mail, identifica todos os
clusters da organização e faz chamadas para a API adicionando esse
usuário como administrador em cada cluster. Tudo de forma automática,
cluster por cluster.
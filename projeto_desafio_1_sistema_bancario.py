# imports
import os
import time

from dataclasses import dataclass, field
from typing import ClassVar 
from datetime import datetime, date

# ---------------------------------------------------------------------------------------------
# cadastro cliente
@dataclass
class Cliente:
    # variável de classe (o contador global)
    _proximo_id: ClassVar[int] = 1

    nome: str
    data_nascimento: date
    cpf: str # armazenar apenas os números do cpf e deve ser único, não deve haver mais de um cadastro com o mesmo cpf
    endereco: str # formato: logradouro, número, bairro, cidade, estado    
    telefone: str    
    data_cadastro: datetime = field(init=False, default_factory=datetime.now)
    codigo: str = field(init=False) 
    @property
    def cpf_formatado(self):
        c = self.cpf
        return f"{c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}"
    @property
    def cpf_mascarado(self):
        c = self.cpf
        return f"{c[:3]}.***.***-{c[9:]}"
    @property
    def telefone_formatado(self):
        t = self.telefone
        if len(t) == 11:  # Celular: (XX) XXXXX-XXXX
            return f"({t[:2]}) {t[2:7]}-{t[7:]}"
        elif len(t) == 10:  # Fixo: (XX) XXXX-XXXX
            return f"({t[:2]}) {t[2:6]}-{t[6:]}"
        return t  # Retorna o original caso não tenha o tamanho esperado
    
    def __post_init__(self):
        # Toda vez que um cliente é criado, ele pega o ID atual e soma 1 para o próximo
        self.codigo = f"{Cliente._proximo_id:08d}"
        Cliente._proximo_id += 1

# cadastro conta bancária
@dataclass
class ContaBancaria:
    _proxima_conta: ClassVar[int] = 1
    
    cod_cliente: str
    saldo: float = 0.00
    numero_saques: int = 0
    tipo_conta: str = field(init=False, default="Conta Corrente")
    data_abertura: datetime = field(init=False, default_factory=datetime.now)
    agencia: str = field(init=False,default="0001")
    conta: str = field(init=False)
    # Propriedade para o Extrato comum
    @property
    def data_formatada(self):
        return self.data_abertura.strftime("%d/%m/%Y %H:%M")
    # Propriedade para Auditoria/Comprovante (com milissegundos)
    @property
    def data_precisa(self):
        return self.data_abertura.strftime("%d/%m/%Y %H:%M:%S.%f")[:-2]
    @property
    def saldo_formatado(self):
        return f"R$ {self.saldo:10.2f}"

    def __post_init__(self):
        # Toda vez que um cliente é criado, ele pega o ID atual e soma 1 para o próximo
        self.conta = f"{ContaBancaria._proxima_conta:08d}"
        ContaBancaria._proxima_conta += 1

# cadastro transacao
@dataclass
class Transacao:
    _proximo_codigo: ClassVar[int] = 1

    cod_cliente: str
    cod_agencia: str
    cod_conta: str
    valor: float
    tipo: str
    # O default_factory garante que cada cliente tenha sua própria hora de criação
    data: datetime = field(init=False,default_factory=datetime.now)    
    codigo: str = field(init=False)
    # Propriedade para o Extrato comum
    @property
    def data_formatada(self):
        return self.data.strftime("%d/%m/%Y %H:%M")
    # Propriedade para Auditoria/Comprovante (com milissegundos)
    @property
    def data_precisa(self):
        return self.data.strftime("%d/%m/%Y %H:%M:%S.%f")[:-2]
    @property
    def valor_formatado(self):
        return f"R$ {self.valor:10.2f}"
    def __post_init__(self):        
        self.codigo = f"{Transacao._proximo_codigo:08d}"
        Transacao._proximo_codigo += 1

# ---------------------------------------------------------------------------------------------
# lista de clientes
lista_clientes = []
# lista de contas
lista_conta = []
# lista de transações (depositos ou saques)
lista_transacoes = []
# ---------------------------------------------------------------------------------------------
def limpar_tela(segundos=1):
    # aguarda a quantidade de segundos informada na variável SEGUNDOS
    time.sleep(segundos)
    
    # limpa a tela
    os.system('cls' if os.name == 'nt' else 'clear')

def limpar_tela_instantaneo():
    # aguarda a quantidade de segundos informada na variável SEGUNDOS
    time.sleep(0)
    
    # limpa a tela
    os.system('cls' if os.name == 'nt' else 'clear')
# ---------------------------------------------------------------------------------------------
# função para cadastro de clientes
def cadastro_cliente(nome, data_nascimento_str, cpf, endereco, telefone, **demais_dados):
    cpf_limpo = ''.join(filter(str.isdigit, cpf))
    tel_limpo = ''.join(filter(str.isdigit, telefone))
    if len(cpf_limpo) != 11:
        print("Erro no cadastro do cliente: O CPF deve conter exatamente 11 dígitos.")
        return
    if any(cliente.cpf == cpf_limpo for cliente in lista_clientes):
        print(f"Erro no cadastro do cliente: Já existe um cliente cadastrado com o CPF {cpf_limpo} informado.\n")
        return
    data_nascimento = datetime.strptime(data_nascimento_str,'%d/%m/%Y').date()
    idade = date.today().year - data_nascimento.year - ((date.today().month, date.today().day) < (data_nascimento.month, data_nascimento.day))
    if idade < 18:
        print("Erro no cadastro do cliente: O cliente deve ter 18 anos completos.")
        return
    # Verifica o tamanho (com DDD, deve ter 10 ou 11 dígitos)
    if len(tel_limpo) not in [10, 11]:
        print("Erro no cadastro do cliente: Telefone deve ter 10 (fixo) ou 11 (celular) dígitos com DDD.")
        return
    novo = Cliente(
        nome=nome, 
        data_nascimento=data_nascimento,
        cpf=cpf_limpo,
        endereco=endereco, 
        telefone=tel_limpo, 
        **demais_dados
    )
    lista_clientes.append(novo)
    # conta = ContaBancaria(novo.codigo)    
    # lista_conta.append(conta)
    cadastra_conta(novo.codigo)
    print(f"Novo cliente cadastrado com sucesso!\nCódigo: {novo.codigo}\nNome: {novo.nome}\n")
# ---------------------------------------------------------------------------------------------
def cadastra_conta(cod_cliente):
    conta = ContaBancaria(cod_cliente)    
    lista_conta.append(conta)
# ---------------------------------------------------------------------------------------------
def relatorio_clientes(parametro1=None):
    clientes = []
    contas = []
    if parametro1 is None:
        clientes = lista_clientes        
    if isinstance(parametro1,str):
        registro_cliente = next((cliente for cliente in lista_clientes if cliente.codigo == parametro1),None)
        if not registro_cliente:
            print(f"Erro: Cliente com código {parametro1} não encontrado.")
            return
        clientes = [registro_cliente]
    if isinstance(parametro1,list):
        clientes = parametro1
    if not clientes:
        print("Não há clientes cadastrados.")
        return
    # dicionario_contas = {cnt.cod_cliente: cnt for cnt in lista_conta}

    print("|| " + "=" * 144 + " ||")
    print(f"|| {'RELATÓRIO DE CLIENTES':^144} ||")
    print("|| " + "-" * 144 + " ||")
    print(f"|| {'CÓD_CLIENTE':^8} | {'NOME':^18} | {'TELEFONE':^12} | {'SALDO':^13} | {'QTD_SAQUES':^10} | {'TIPO_CONTA':^14} | {'DATA_ABERTURA':^24} | {'AGENCIA':^8} | {'CÓD_CONTA':^10} ||")
    print("|| " + "-" * 144 + " ||")
    
    # data_formatada = cliente.data_cadastro.strftime("%d/%m/%Y")
    for cliente in clientes:
        # O formato :.2f garante que o saldo sempre tenha duas casas decimais
        conta = next((cnt for cnt in lista_conta if cnt.cod_cliente == cliente.codigo), None)
        
        tipo_conta = conta.tipo_conta if conta else 'N/A'
        data_abertura = conta.data_abertura.strftime("%d/%m/%Y %H:%M:%S:%f")[:-2] if conta else 'N/A'
        agencia = conta.agencia if conta else 'N/A'
        cod_conta = conta.conta if conta else 'N/A'
        saldo_conta = conta.saldo if conta else 'N/A'
        num_saques = conta.numero_saques if conta else 'N/A'

        print(f"|| {cliente.codigo:^11} | {cliente.nome:<18} | {cliente.telefone:^12} | R$ {saldo_conta:10.2f} | {num_saques:10} | {tipo_conta:14} | {data_abertura:16} | {agencia:8} | {cod_conta:10} ||")
    
    print("|| " + "=" * 144 + " ||")
# ---------------------------------------------------------------------------------------------
def comprovante(*,cod_cliente,cod_agencia,cod_conta,valor,tipo_conta,cod_transacao,data_transacao,transacao):
    texto = f"COMPROVANTE DE {transacao}"
    print("|| " + "=" * 56 + " ||")
    print(f"|| {texto:^56} {'||'}")
    print("|| " + "-" * 56 + " ||")

    print(f"|| Código do cliente: {cod_cliente:>8} {'||':>31}")
    print(f"|| Código da agência: {cod_agencia:>4} {'||':>35}")
    print(f"|| Código da conta: {cod_conta:>10} {'||':>31}")
    print(f"|| Tipo da conta: {tipo_conta:>18} {'||':>25}")
    
    print("|| " + "-" * 56 + " ||")
    print(f"|| {'COD_TRANSACAO':^13} | {'VALOR':^13} | {'DATA':^24} ||")
    print("|| " + "-" * 56 + " ||")
    valor = f"{valor:10.2f}"
    print(f"|| {cod_transacao:^13} | R$ {valor:>10} | {data_transacao.strftime("%d/%m/%Y %H:%M:%S:%f")[:-2]:^16} ||")

    print("|| " + "=" * 56 + " ||")
# ---------------------------------------------------------------------------------------------
def saque(*,cod_cliente, cod_agencia, cod_conta, valor_saque):
    # valor_saque máximo de saque
    valor_max_saque = 1000000001.00
    # quantidade máxima de saques diários
    qtd_max_saques = 3
    # Busca o cliente através do código: cod_cliente
    cliente_encontrado = next((cliente for cliente in lista_clientes if cliente.codigo == cod_cliente), None)
    # verifica se o cliente foi encontrado
    conta = next((cnt for cnt in lista_conta if cnt.conta == cod_conta and cnt.agencia==cod_agencia and cnt.cod_cliente == cod_cliente), None)
    # verifica se a conta foi encontrada    
    if not cliente_encontrado:
        print(f"Erro saque: Cliente {cod_cliente} não localizado.")
        return
    if not conta:
        print(f"Erro saque: O cliente {cliente_encontrado.codigo} não possui a conta informada: {cod_conta}.")
        return
    if valor_saque > conta.saldo:
        print(f"Erro saque: Saldo insuficiente.")
        return
    if valor_saque > valor_max_saque:
        print(f"Erro saque: Valor máximo permitido é de R$ {valor_max_saque}.")
        return    
    hoje = datetime.now().date()
    qtd_saques_hoje = 0

    for transacao in reversed(lista_transacoes):
        # Se a data da transação for anterior a hoje, podemos parar de procurar
        if transacao.data.date() < hoje:
            break        
        if transacao.cod_cliente == cod_cliente and transacao.tipo == 'S':
            qtd_saques_hoje += 1

    if qtd_saques_hoje >= qtd_max_saques:
        print('Erro saque: Limite de {qtd_max_saques} saques diários atingido.')
        return
    
    conta.saldo -= valor_saque
    conta.numero_saques += 1

    transacao = Transacao(cliente_encontrado.codigo, conta.agencia, conta.conta, valor_saque,"S")
    lista_transacoes.append(transacao)
    #print(f"Saque de R$ {valor_saque:.2f} da conta {conta.conta} realizado!\n\n")
    comprovante(cod_cliente=cliente_encontrado.codigo,cod_agencia=conta.agencia,cod_conta=conta.conta,valor=valor_saque,tipo_conta=conta.tipo_conta,cod_transacao=transacao.codigo,data_transacao=transacao.data,transacao='SAQUE')
# ---------------------------------------------------------------------------------------------
def deposito(*,cod_cliente, cod_agencia, cod_conta,valor_deposito):
    cliente_encontrado = next((cliente for cliente in lista_clientes if cliente.codigo == cod_cliente), None)
    if not cliente_encontrado:
        print(f"Erro depósito: Cliente {cod_cliente} não localizado.")
        return
    if valor_deposito < 1:
        print(f"Erro depósito: Valor informado é inválido.")
        return    
    
    conta = next((cnt for cnt in lista_conta if cnt.conta == cod_conta and cnt.agencia==cod_agencia and cnt.cod_cliente == cod_cliente), None)
    if not conta:
        print(f"Erro depósito: O cliente {cliente_encontrado.codigo} não possui a conta informada: {cod_conta}.")
        return

    conta.saldo += valor_deposito
    
    transacao = Transacao(cliente_encontrado.codigo, conta.agencia, conta.conta, valor_deposito,"D")
    lista_transacoes.append(transacao)
    
    # print(f"Deposito de R$ {valor_deposito:.2f} realizado para o cliente {cliente_encontrado.nome}. Código transação: {transacao.codigo}")
    comprovante(cod_cliente=cliente_encontrado.codigo,cod_agencia=conta.agencia,cod_conta=conta.conta,valor=valor_deposito,tipo_conta=conta.tipo_conta,cod_transacao=transacao.codigo,data_transacao=transacao.data,transacao='DEPÓSITO')
# ---------------------------------------------------------------------------------------------
def extrato(*,cod_cliente, cod_agencia,cod_conta,limite_transacoes=10):
    transacoes = []

    # transacoes = [t for t in lista_transacoes if t.cod_cliente == cod_cliente and t.cod_conta == cod_conta and t.cod_agencia == cod_agencia] 
    transacoes = list(filter(lambda t: t.cod_cliente == cod_cliente and t.cod_conta == cod_conta and t.cod_agencia == cod_agencia,reversed(lista_transacoes)))[:limite_transacoes]

    if not transacoes:
        print(f"Erro extrato: Cliente com código {cod_cliente} não possui transações na conta.")
        return
    conta = next((cnt for cnt in lista_conta if cnt.conta == cod_conta and cnt.agencia==cod_agencia and cnt.cod_cliente == cod_cliente), None)
    if not conta:
        print(f"Erro depósito: O cliente {cod_cliente} não possui a conta informada: {cod_conta}.")
        return
        
    print("|| " + "=" * 65 + " ||")
    print(f"|| {'EXTRATO DE TRANSAÇÕES':^65} ||")
    print("|| " + "-" * 65 + " ||")
    print(f"|| Código do cliente: {conta.cod_cliente:>8} {'||':>40}")
    print(f"|| Código da agência: {conta.agencia:>4} {'||':>44}")
    print(f"|| Código da conta: {conta.conta:>10} {'||':>40}")
    print(f"|| Tipo da conta: {conta.tipo_conta:>18} {'||':>34}")
    saldo_conta = ""
    saldo_conta = f"R$ {conta.saldo:10.2f}"
    print(f"|| Saldo da conta: {saldo_conta:>16} {'||':>35}")
    print("|| " + "-" * 65 + " ||")
    print(f"|| {'COD_TRANSACAO':^13} | {'TIPO':^6} | {'VALOR':^13} | {'DATA':^24} ||")
    print("|| " + "-" * 65 + " ||")
    for t in transacoes:
        valor = ""
        valor = f"{t.valor:10.2f}"
        print(f"|| {t.codigo:^13} | {t.tipo:^6} | R$ {valor:>10} | {t.data.strftime("%d/%m/%Y %H:%M:%S:%f")[:-2]:16} ||") 

    print("|| " + "=" * 65 + " ||")
# ---------------------------------------------------------------------------------------------
cadastro_cliente('Guilherme', '01/06/1991','8-899-775-566-1','Rua das Flores, 10', '85-3333-2221')
cadastro_cliente('João Souza', '02/07/1989', '115-599-886-61', 'Rua Bahia, 123', '45-9-3444-5555')
# cadastro_cliente("Maria Silva", '17/05/1979', '12345678912','Av. Central, 500', '9988-7766')
# cadastro_cliente('João Pereira', '01/06/2001','78997755661','Rua das Flores, 77', '3333-7575')
# cadastro_cliente('Minervina Pereira', '01/09/2000','77777755661','Rua Nacional, 103', '9999-7575')
# ---------------------------------------------------------------------------------------------
deposito(cod_cliente='00000001',cod_agencia='0001',cod_conta='00000001',valor_deposito=1000.00) # 1.000,00
# ---------------------------------------------------------------------------------------------
saque(cod_cliente='00000001',cod_agencia='0001',cod_conta='00000001',valor_saque=100.00) # 100,00
# ---------------------------------------------------------------------------------------------
def menu_principal():
    while True:
        limpar_tela_instantaneo()
        print("\n" + "="*30)
        print(f"{'SISTEMA BANCÁRIO':^30}")
        print("="*30)
        print("[1] - Sacar")
        print("[2] - Depositar")
        print("[3] - Extrato")
        print("[4] - Cadastrar Cliente")
        print("[5] - Nova Conta")
        print("[6] - Relatório de Clientes")
        print("[0] - Sair")
        print("="*30)
        
        opcao = input("Escolha uma opção: ").strip()
        
        if not opcao: # Evita erro se você der Enter vazio
            limpar_tela_instantaneo()
            continue
        
        if opcao == "1":
            limpar_tela_instantaneo()
            print("\n" + "="*30)
            print(f"{'SAQUE':^30}")
            print("="*30)
            cod_cliente = input("Código do Cliente: ")
            cod_agencia = input("Código da agência: ")
            cod_conta = input("Código da conta: ")
            valor = float(input("Valor do Saque: R$ "))
            print("="*30 + "\n\n")

            saque(cod_cliente=cod_cliente, cod_agencia=cod_agencia, cod_conta=cod_conta, valor_saque=valor)

            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()

        elif opcao == "2":
            limpar_tela_instantaneo()
            print("\n" + "="*30)
            print(f"{'DEPÓSITO':^30}")
            print("="*30)
            cod_cliente = input("Código do Cliente: ")
            cod_agencia = input("Código da agência: ")
            cod_conta = input("Código da conta: ")
            valor = float(input("Valor do depósito: R$ "))
            print("="*30 + "\n\n")

            deposito(cod_cliente=cod_cliente, cod_agencia=cod_agencia, cod_conta=cod_conta, valor_deposito=valor)

            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()

        elif opcao == "3":
            limpar_tela_instantaneo()
            print("\n" + "="*30)
            print(f"{'EXTRATO CLIENTE':^30}")
            print("="*30)
            cod_cliente = input("Código do Cliente: ")
            cod_agencia = input("Código da agência: ")
            cod_conta = input("Código da conta: ")
            print("="*30 + "\n\n")

            extrato(cod_cliente=cod_cliente, cod_agencia=cod_agencia, cod_conta=cod_conta)

            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()

        elif opcao == "4":
            limpar_tela_instantaneo()
            print("\n" + "="*30)
            print(f"{'CADASTRO CLIENTE':^30}")
            print("="*30)
            nome = input("Nome: ")            
            data_nascimento = input("Data de nascimento (dd/mm/aaaa): ")
            cpf = input("CPF: ")
            endereco = input("Endereço: ")
            telefone = input("Telefone: ")
            print("="*30 + "\n\n")

            cadastro_cliente(nome=nome, data_nascimento_str=data_nascimento, cpf=cpf, endereco=endereco,telefone=telefone)

            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()

        elif opcao == "5":
            limpar_tela_instantaneo()
            print("\n" + "="*30)
            print(f"{'CADASTRO CONTA':^30}")
            print("="*30)
            cod_cliente = input("Código do cliente: ")
            cadastra_conta(cod_cliente)
            print("="*30 + "\n\n")

            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()

        elif opcao == "6":
            limpar_tela_instantaneo()

            relatorio_clientes()
            
            input("Pressione [ENTER] para voltar ao menu.")
            limpar_tela()
            
        elif opcao == "0":
            print("Encerrando o sistema. Até logo!")
            limpar_tela()
            break

        else:
            print("Opção inválida! Tente novamente.")
            limpar_tela()
# ---------------------------------------------------------------------------------------------
menu_principal()
# ---------------------------------------------------------------------------------------------
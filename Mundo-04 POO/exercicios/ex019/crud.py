import sqlite3

from rich import box, print
from rich.table import Table
from sistema import *

nome_banco = 'cadastro.db'
def criar_banco() -> bool:
    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('''
            CREATE TABLE IF NOT EXISTS pessoas (
            cod INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            altura REAL NOT NULL
            );
            ''')
            return True
    except sqlite3.Error as erro: 
        print(f'[red]Falha na criação do banco: {erro}[/]')
        return False

def cadastro_em_massa():
    cad_pessoas = [
        ("1", "Gustavo", "1.84"),
        ('2', 'Gabriela', '1.63'),
        ('3', 'Pedro', '2.02'),
        ('4', 'Mariana', '1.72'),
    ]

    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.executemany('''
            INSERT INTO pessoas
            (cod, nome, altura)
            VALUES
            (?, ?, ?)
            ''', cad_pessoas)

    except sqlite3.Error as erro:
        print('[red][ERRO] Falha ao fazer cadastro em massa[/]')


def cadastrar_pessoa() -> bool:
    menu_cadastro()

    #Leitura e Validação dos dados
    val_nome = input(f'{color['orange']}Nome: {color['limpo']}').strip()
    if not val_nome:
        print('[red][ERRO] O nome é um campo obrigatório![/]')
        return False

    val_altura = input(f'{color['orange']}Altura (metros): {color['limpo']}').strip().replace(',','.')
    if not val_altura:
        print('[red][ERRO] A altura é um campo obrigatório![/]')
        return False

    try:
        altura = float(val_altura)
        if altura <= 0.30 or altura > 3.6:
            print('[red][ERRO] Valor incoerente para altura![/]')
            return False

    except ValueError:
        print('[red][ERRO] A altura precisa ser um número.[/]')
        return False

    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('''
            INSERT INTO pessoas
            (nome, altura)
            VALUES
            (?, ?)
            ''', (val_nome, val_altura))
            print(f'[green]Cadastro de [bold white]{val_nome}[/] realizado com sucesso![/]')
            return True
    except sqlite3.Error as erro:
        print(f'[red][ERRO] Falha no cadastro no banco: {erro}[/]')
        return False

def listar_pessoas(bool: bool = True) -> bool:
    if bool:
        menu_listagem()
    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('''
SELECT cod, nome, altura FROM pessoas
ORDER BY nome;''')
            primeiro = cur.fetchone()
            if not primeiro:
                print('[AVISO] Nenhuma pessoa foi cadastrada até agora.')
                return True
            
            tabela = Table(title='Listagem de Cadastro', header_style='orange_red1', border_style='dodger_blue1', box=box.HEAVY)
            tabela.add_column('COD')
            tabela.add_column('NOME')
            tabela.add_column('ALTURA')

            tabela.add_row(str(primeiro[0]), primeiro[1], f'{primeiro[2]}m')
            for cod, nome, altura in cur:
                tabela.add_row(str(cod), nome, f'{altura}m')

            print(tabela)
            return True
    except sqlite3.Error as erro:
        print(f'[ERRO] Falha ao acessar o banco: {erro}')
        return False

def atualizar_pessoa() -> bool:
    menu_atualizacao()

    listar_pessoas()
    entrada_cod = input('Informe o cod para alteração: ').strip()
    if not entrada_cod.isdigit():
        print('[ERRO] código inválido')
        return False

    vcod = int(entrada_cod)

    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('SELECT nome, altura FROM pessoas WHERE cod = ?', (vcod,))
            pessoa = cur.fetchone()

            if not pessoa:
                print(f'[ERRO] Pessoa com código {vcod} não encontrada no banco.')
                return False

            vnome, valtura = pessoa

            print('[ALERTA] Pressione [ENTER] sem digitar nada para manter o valor atual.')

            nnome = input(f'Novo nome [{vnome}]: ').strip()
            if not nnome:
                nnome = vnome

            naltura = input(f'Nova altura [{valtura:.2f}m]: ').strip().replace(',','.')
            if not naltura:
                naltura = valtura

            else:
                try:
                    nalturaf = float(naltura)
                    if nalturaf <= 0 or nalturaf > 3:
                        print('[ERRO] Altura inválida.')
                        return False

                except ValueError:
                    print('[ERRO] A altura deve ser um número real.')

            cur.execute('UPDATE pessoas SET nome =  ?, altura = ? WHERE cod = ?;', (nnome, nalturaf, vcod))
            print(f'Cadastro de {nnome} alterado com sucesso!')
            return True
    except sqlite3.Error as e:
        print(f'[ERRO] Falha no banco: {e}')


def excluir_pessoa() -> bool:
    menu_exclusao()
    listar_pessoas(False)
    entrada_cod = input('Informe o código da pessoa a excluir: ').strip()
    if not entrada_cod.isdigit():
        print('[ERRO] Código inválido')
        return False

    vcod = int(entrada_cod)

    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('''
SELECT nome, altura FROM pessoas
WHERE cod = ?;''',(vcod,))
            pessoa = cur.fetchone()

            if not pessoa:
                print(f'[ERRO] Pessoa com código {vcod} não encontrada.')
                return False
            
            vnome, valtura = pessoa
            print(f'\nEncontrei o registro {vnome} com {valtura:.2f}m de altura.')

            conf = input('Tem certeza que deseja ecxcluir? [S/N]: ').strip().upper()
            if conf != 'S':
                print('[AVISO] Exclusão foi cancelada')
                return True

            cur.execute('''
DELETE FROM pessoas
WHERE cod = ?;''', (vcod,))
            print(f'[AVISO] Acabei de excluir os dados de {vnome}')
            return True


    except sqlite3.Error as erro:
        print(f'[ERRO] Falha ao excluir: {erro}')


def buscar_pessoa_por_nome() -> bool:
    menu_busca()
    termo = input(f'{color['orange']}Digite o nome (ou parte dele) para buscar: {color['limpo']}').strip()

    if not termo:
        return False

    try:
        with sqlite3.connect(nome_banco) as db:
            cur = db.cursor()
            cur.execute('''
SELECT cod, nome, altura FROM pessoas
WHERE nome LIKE ?
ORDER BY nome;''', (f'%{termo}%',))
            primeiro = cur.fetchone()
            if not primeiro:
                print("[AVISO] Nenhuma pessoa foi encontrada com 'g'")
                return True
            
            tabela = Table(title=f'Listagem Por Busca: {termo}', header_style='orange_red1', border_style='dodger_blue1', box=box.HEAVY)
            tabela.add_column('COD')
            tabela.add_column('NOME')
            tabela.add_column('ALTURA')

            tabela.add_row(str(primeiro[0]), primeiro[1], f'{primeiro[2]}m')
            for cod, nome, altura in cur:
                tabela.add_row(str(cod), nome, f'{altura}m')

            print(tabela)
            return True

    except sqlite3.Error as erro:
        print(f'[ERRO] Falha ao buscar no banco: {erro}')
        return False
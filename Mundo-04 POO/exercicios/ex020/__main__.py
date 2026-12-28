import peewee

db = peewee.SqliteDatabase("cad.db")


class Pessoa(peewee.Model):
    nome = peewee.CharField(max_length=40, unique=True, null=False)
    bairro = peewee.CharField(max_length=50)

    class Meta:
        database = db
        table_name = "tab_pessoa"


try:
    with db.connection_context():
        db.create_tables([Pessoa])
        print("Tabela criada com sucesso!")
except Exception as e:
    print(f"Algo deu errado: {e}")

# Inclusão de Pessoas
try:
    with db.connection_context():
        nova, status = Pessoa.get_or_create(nome="André", bairro="Botafogo")
        if status:
            print("Nova pessoa cadastrada com sucesso")
            

        else:
            print("Não consegui cadastrar a pessoa")

except Exception as e:
    print(f"Algo deu errado: {e}")


# Listagem de Pessoas
try:
    with db.connection_context():
        galera = Pessoa.select().order_by(Pessoa.nome)
        # print(galera.sql())

        if galera.exists():
            for p in galera:
                print(p.nome, p.bairro)
        else:
            print("Pessoa não foi encotrada!")
except Exception as e:
    print(f"Algo deu errado: {e}")

# Alteração de Dados
try:
    with db.connection_context():
        pess = Pessoa.get_by_id(5)
        pess.nome = "Bárbara"
        pess.save()
        print("Registro atualizado com sucesso!")
except Pessoa.DoesNotExist:
    print("A pessoa a ser alterada não foi encontrada")

# Exclusão de Dados
try:
    with db.connection_context():
        pess = Pessoa.get_by_id(40)
        pess.delete_instance()
        print("Registro apagado com sucesso!")
except Pessoa.DoesNotExist:
    print("A pessoa a ser excluida não foi encontrada")

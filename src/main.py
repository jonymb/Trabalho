import os
from pprint import pprint

from dotenv import load_dotenv
from pymongo import ASCENDING

from crud import MongoCRUD

def env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Variável de ambiente obrigatória ausente: {name}")
    return value

def demo() -> None:
    load_dotenv()
    uri = env("MONGODB_URI", "mongodb://root:example@localhost:27017/?authSource=admin")
    db_name = env("DB_NAME", "demo_db")
    collection_name = env("COLLECTION_NAME", "people")

    crud = MongoCRUD(uri, db_name, collection_name)
    crud.connect()
    print("✅ Conectado com sucesso!\n")

    # (Re)cria índices
    crud.create_indexes()
    print("📌 Índices criados (uniq_email, idx_age)\n")

    # CREATE
    print("=== CREATE ===")
    people = [
        {"name": "Ana", "email": "ana@example.com", "age": 28, "tags": ["vip", "br"]},
        {"name": "Bruno", "email": "bruno@example.com", "age": 22, "tags": ["new"]},
        {"name": "Carla", "email": "carla@example.com", "age": 35, "tags": ["vip", "sp"]},
    ]
    inserted_ids = crud.create(people)
    print(f"Inseridos _ids: {inserted_ids}\n")

    # READ - listar todos
    print("=== READ: todos ===")
    docs = list(crud.read(sort=[("age", ASCENDING)]))
    for d in docs:
        pprint(d)
    print()

    # READ - filtro por idade >= 25
    print("=== READ: idade >= 25 ===")
    docs = list(crud.read({"age": {"$gte": 25}}, sort=[("age", ASCENDING)]))
    for d in docs:
        pprint(d)
    print()

    # UPDATE - aumentar idade de quem é 'vip' em +1
    print("=== UPDATE: +1 age onde 'vip' ===")
    result = crud.update({"tags": "vip"}, {"$inc": {"age": 1}}, many=True)
    print(f"Resultado: {result}\n")

    # READ - conferir atualização
    print("=== READ: conferir atualização ===")
    docs = list(crud.read({"tags": "vip"}, sort=[("age", ASCENDING)]))
    for d in docs:
        pprint(d)
    print()

    # DELETE - apagar Bruno
    print("=== DELETE: email == bruno@example.com ===")
    deleted = crud.delete({"email": "bruno@example.com"})
    print(f"Removidos: {deleted}\n")

    # READ final
    print("=== READ: final ===")
    docs = list(crud.read(sort=[("age", ASCENDING)]))
    for d in docs:
        pprint(d)
    print()

    # Limpeza opcional (descomente se quiser apagar a collection ao final)
    # crud.drop()

    crud.close()
    print("🔒 Conexão fechada.")

if __name__ == "__main__":
    demo()

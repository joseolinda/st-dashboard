# Mini Data warehouse

Instale as dependências:

```bash
python -m venv venv
# source venv/bin/activate  # Linux/Mac   
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

Execute o script de ETL:

```bash
python etl.py
```

O script `etl.py` irá extrair os dados de um arquivo CSV, transformá-los e carregá-los em um banco de dados SQLite (ou, neste exemplo, em csv para cada dimensão e fato).

Execute o app Streamlit para visualizar os dados:

```bash
streamlit run app_v1.py
```

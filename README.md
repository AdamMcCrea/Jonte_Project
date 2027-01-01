venv is needed so need to create venv and install requirements (add later!!!)

        python -m venv .venv
        .venv\Scripts\Activate.ps1
        pip install -r requirements.txt


to run bell memory:
        
        python -m ui.run_adam_bell_mem

to run tests:

        python -m pytest tests/

        pytest tests/test_adam_bell_mem.py

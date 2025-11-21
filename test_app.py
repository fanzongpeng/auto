from app import create_app

try:
    app = create_app()
    print('App created successfully')
    print('Available routes:')
    for rule in app.url_map.iter_rules():
        print(f'  {rule.rule} -> {rule.methods}')
except Exception as e:
    print(f'Error creating app: {e}')
    import traceback
    traceback.print_exc()
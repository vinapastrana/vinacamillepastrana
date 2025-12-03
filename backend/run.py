from app import create_app

app = create_app()

@app.route('/')
def home():
    return '✅ BACKEND IS WORKING! CocoLumber API is running!'

@app.route('/api/test')
def test():
    return {'message': 'API is working!', 'status': 'success'}

# Print all routes
print("Registered routes:")
for rule in app.url_map.iter_rules():
    print(f"{rule.rule} -> {rule.endpoint}")

if __name__ == '__main__':
    app.run(debug=True)
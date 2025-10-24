from flask import Flask, render_template, request, jsonify
from dtn_simulation import run_simulation

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/simulate', methods=['POST'])
def simulate():
    data = request.json
    result = run_simulation(
        NUM_NODES=int(data['nodes']),
        TRANSMISSION_RANGE=int(data['range']),
        NODE_SPEED=float(data['speed']),
        SIMULATION_TIME=1000
    )
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)

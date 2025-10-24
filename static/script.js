document.getElementById('nodeCount').oninput = e => {
  document.getElementById('nodeCountLabel').innerText = e.target.value;
};
document.getElementById('speed').oninput = e => {
  document.getElementById('speedLabel').innerText = e.target.value;
};
document.getElementById('range').oninput = e => {
  document.getElementById('rangeLabel').innerText = e.target.value;
};

document.getElementById('runSim').addEventListener('click', async () => {
  const data = {
    nodes: document.getElementById('nodeCount').value,
    speed: document.getElementById('speed').value,
    range: document.getElementById('range').value
  };

  document.getElementById('output').innerHTML = "Running simulation...";
  const response = await fetch('/simulate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  const result = await response.json();

  document.getElementById('output').innerHTML = `
    <h3>Results</h3>
    <p>Delivered: ${result.delivered}</p>
    <p>Delivery Time: ${result.delivery_time}</p>
    <p>First Hop Time: ${result.first_hop_time}</p>
    <p>Total Transfers: ${result.transfers}</p>
  `;
});

from flask import Flask, jsonify, render_template_string, send_file
import csv
import time
import os
import math
import random

app = Flask(__name__)

temps = []
hums = []

file_path = "data_log.csv"

if not os.path.exists(file_path):
    with open(file_path, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Time", "Temperature", "Humidity"])

_start_time = time.time()

def get_mock_readings():
    elapsed = time.time() - _start_time
    base_temp = 24.0 + 4.0 * math.sin(elapsed / 30.0)
    base_hum  = 55.0 + 10.0 * math.sin(elapsed / 45.0 + 1.0)
    noise_t = random.uniform(-0.3, 0.3)
    noise_h = random.uniform(-0.5, 0.5)
    temp = round(base_temp + noise_t, 1)
    hum  = round(base_hum  + noise_h, 1)
    return temp, hum

html = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>EnviroSense — Smart Monitoring</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>
:root {
    --bg:       #080b10;
    --surface:  #0d1117;
    --panel:    #111820;
    --border:   #1e2d3d;
    --accent-t: #ff6b35;
    --accent-h: #00d4ff;
    --accent-ok:#22d3a5;
    --danger:   #ff3b5c;
    --text-1:   #e8f0fa;
    --text-2:   #7a9bb5;
    --text-3:   #3d5a74;
    --glow-t:   rgba(255,107,53,0.35);
    --glow-h:   rgba(0,212,255,0.35);
    --glow-ok:  rgba(34,211,165,0.25);
}

*, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }

html { scroll-behavior: smooth; }

body {
    font-family: 'Syne', sans-serif;
    background: var(--bg);
    color: var(--text-1);
    min-height: 100vh;
    overflow-x: hidden;
}

body::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 60% 40% at 15% 0%, rgba(255,107,53,0.06) 0%, transparent 60%),
        radial-gradient(ellipse 50% 40% at 85% 100%, rgba(0,212,255,0.06) 0%, transparent 60%);
    pointer-events: none;
    z-index: 0;
}

.noise {
    position: fixed;
    inset: 0;
    opacity: 0.025;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    background-size: 200px;
    pointer-events: none;
    z-index: 1;
}

.wrapper {
    position: relative;
    z-index: 2;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 32px 80px;
}

header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 32px 0 40px;
    border-bottom: 1px solid var(--border);
}

.brand {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-icon {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--accent-t), #ff3b5c);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    box-shadow: 0 0 24px var(--glow-t);
}

.brand-name {
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.5px;
    color: var(--text-1);
}

.brand-sub {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: var(--text-3);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 2px;
}

.header-right {
    display: flex;
    align-items: center;
    gap: 20px;
}

.conn-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 8px 16px;
    border-radius: 100px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-2);
    transition: all 0.4s ease;
}

.conn-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--text-3);
    transition: all 0.4s ease;
}

.conn-badge.online {
    border-color: var(--accent-ok);
    color: var(--accent-ok);
    box-shadow: 0 0 12px var(--glow-ok);
}
.conn-badge.online .conn-dot {
    background: var(--accent-ok);
    box-shadow: 0 0 8px var(--accent-ok);
    animation: blink 2s ease-in-out infinite;
}
.conn-badge.offline {
    border-color: var(--danger);
    color: var(--danger);
}
.conn-badge.offline .conn-dot {
    background: var(--danger);
}

@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

.timestamp {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    color: var(--text-3);
    letter-spacing: 1px;
}

.mock-badge {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 5px 12px;
    border-radius: 100px;
    border: 1px solid rgba(255,107,53,0.3);
    background: rgba(255,107,53,0.07);
    color: var(--accent-t);
}

.section-label {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--text-3);
    margin-bottom: 20px;
    margin-top: 48px;
    display: flex;
    align-items: center;
    gap: 12px;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

.metrics-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1.1fr;
    gap: 20px;
}

.metric-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 32px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.4s, box-shadow 0.4s;
}

.metric-card::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 20px;
    opacity: 0;
    transition: opacity 0.4s;
}

.metric-card.temp::before {
    background: radial-gradient(ellipse at top left, var(--glow-t), transparent 70%);
}
.metric-card.hum::before {
    background: radial-gradient(ellipse at top left, var(--glow-h), transparent 70%);
}
.metric-card.stats::before {
    background: radial-gradient(ellipse at top left, var(--glow-ok), transparent 70%);
}

.metric-card:hover::before { opacity: 1; }
.metric-card.temp:hover { border-color: var(--accent-t); box-shadow: 0 0 40px rgba(255,107,53,0.12); }
.metric-card.hum:hover { border-color: var(--accent-h); box-shadow: 0 0 40px rgba(0,212,255,0.12); }
.metric-card.stats:hover { border-color: var(--accent-ok); box-shadow: 0 0 40px rgba(34,211,165,0.12); }

.card-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 28px;
}

.card-label {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: var(--text-3);
}

.card-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
}

.temp .card-icon { background: rgba(255,107,53,0.12); }
.hum  .card-icon { background: rgba(0,212,255,0.12); }
.stats .card-icon { background: rgba(34,211,165,0.12); }

.sensor-ring-wrap {
    display: flex;
    align-items: center;
    gap: 24px;
    margin-bottom: 24px;
}

.ring-svg {
    width: 90px;
    height: 90px;
    flex-shrink: 0;
}

.ring-track {
    fill: none;
    stroke: var(--border);
    stroke-width: 5;
}

.ring-fill {
    fill: none;
    stroke-width: 5;
    stroke-linecap: round;
    transition: stroke-dashoffset 1s cubic-bezier(0.4,0,0.2,1), stroke 0.4s;
    transform-origin: center;
    transform: rotate(-90deg);
}

.ring-fill.temp-ring { stroke: var(--accent-t); filter: drop-shadow(0 0 4px var(--accent-t)); }
.ring-fill.hum-ring  { stroke: var(--accent-h); filter: drop-shadow(0 0 4px var(--accent-h)); }

.ring-center {
    position: relative;
}

.big-value {
    font-size: 48px;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -2px;
}
.temp .big-value { color: var(--accent-t); }
.hum  .big-value { color: var(--accent-h); }

.unit {
    font-family: 'DM Mono', monospace;
    font-size: 14px;
    color: var(--text-2);
    margin-left: 2px;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 100px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-top: 10px;
    transition: all 0.4s;
}

.status-pill.normal {
    background: rgba(34,211,165,0.1);
    color: var(--accent-ok);
    border: 1px solid rgba(34,211,165,0.2);
}
.status-pill.high {
    background: rgba(255,59,92,0.1);
    color: var(--danger);
    border: 1px solid rgba(255,59,92,0.2);
    animation: pill-pulse 1.5s ease-in-out infinite;
}

@keyframes pill-pulse {
    0%, 100% { box-shadow: none; }
    50% { box-shadow: 0 0 12px rgba(255,59,92,0.3); }
}

.stats-rows {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.stats-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 18px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
}

.stats-row-label {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--text-3);
}

.stats-row-val {
    font-weight: 700;
    font-size: 18px;
    letter-spacing: -0.5px;
    color: var(--text-1);
}

.stats-unit {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: var(--text-3);
    margin-left: 4px;
}

.bar-container {
    margin-top: 8px;
    height: 3px;
    background: var(--border);
    border-radius: 2px;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 1s ease;
}

.alert-banner {
    display: none;
    align-items: center;
    gap: 16px;
    padding: 18px 28px;
    background: rgba(255,59,92,0.07);
    border: 1px solid rgba(255,59,92,0.3);
    border-radius: 16px;
    margin-top: 24px;
    animation: alert-in 0.4s ease;
}

@keyframes alert-in {
    from { opacity: 0; transform: translateY(-8px); }
    to   { opacity: 1; transform: translateY(0); }
}

.alert-icon {
    font-size: 22px;
    animation: shake 0.5s ease-in-out infinite alternate;
}

@keyframes shake {
    from { transform: rotate(-5deg); }
    to   { transform: rotate(5deg); }
}

.alert-text {
    flex: 1;
}

.alert-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--danger);
    letter-spacing: 0.5px;
}

.alert-sub {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: rgba(255,59,92,0.6);
    margin-top: 3px;
    letter-spacing: 1px;
}

.chart-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 32px;
    position: relative;
    overflow: hidden;
}

.chart-card::after {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-t), var(--accent-h), transparent);
    opacity: 0.5;
}

.chart-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 28px;
}

.chart-title {
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.3px;
}

.chart-legends {
    display: flex;
    gap: 20px;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--text-2);
}

.legend-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
}

.chart-wrap {
    height: 280px;
    position: relative;
}

.download-btn {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 14px 28px;
    background: transparent;
    border: 1px solid var(--border);
    border-radius: 12px;
    color: var(--text-2);
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    cursor: pointer;
    text-decoration: none;
    transition: all 0.3s ease;
    margin-top: 28px;
}

.download-btn:hover {
    border-color: var(--accent-ok);
    color: var(--accent-ok);
    box-shadow: 0 0 20px var(--glow-ok);
}

.footer {
    margin-top: 60px;
    padding-top: 24px;
    border-top: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.footer-text {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: var(--text-3);
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

@keyframes fade-up {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

.metric-card { animation: fade-up 0.6s ease both; }
.metric-card:nth-child(1) { animation-delay: 0.1s; }
.metric-card:nth-child(2) { animation-delay: 0.2s; }
.metric-card:nth-child(3) { animation-delay: 0.3s; }
.chart-card { animation: fade-up 0.6s ease 0.4s both; }

@media (max-width: 900px) {
    .metrics-grid { grid-template-columns: 1fr 1fr; }
    .metric-card.stats { grid-column: 1 / -1; }
}
@media (max-width: 600px) {
    .metrics-grid { grid-template-columns: 1fr; }
    .metric-card.stats { grid-column: auto; }
    .header-right { gap: 10px; }
    .timestamp { display: none; }
}
</style>
</head>

<body>
<div class="noise"></div>

<div class="wrapper">

    <header>
        <div class="brand">
            <div class="brand-icon">⚡</div>
            <div>
                <div class="brand-name">EnviroSense</div>
                <div class="brand-sub">Smart Monitoring System</div>
            </div>
        </div>
        <div class="header-right">
            <div class="mock-badge">Mock Mode</div>
            <div class="timestamp" id="clock">--:--:--</div>
            <div class="conn-badge" id="conn-badge">
                <span class="conn-dot"></span>
                <span id="conn-text">Initializing</span>
            </div>
        </div>
    </header>

    <div class="section-label">Live Sensor Readings</div>

    <div class="metrics-grid">

        <div class="metric-card temp">
            <div class="card-header">
                <div class="card-label">Temperature</div>
                <div class="card-icon">🌡</div>
            </div>
            <div class="sensor-ring-wrap">
                <svg class="ring-svg" viewBox="0 0 90 90">
                    <circle class="ring-track" cx="45" cy="45" r="38"/>
                    <circle class="ring-fill temp-ring" id="temp-ring" cx="45" cy="45" r="38"
                        stroke-dasharray="238.76" stroke-dashoffset="238.76"/>
                </svg>
                <div class="ring-center">
                    <div class="big-value" id="temp">--</div>
                    <div class="unit">°C</div>
                    <div class="status-pill normal" id="temp-status">● Normal</div>
                </div>
            </div>
            <div class="bar-container">
                <div class="bar-fill" id="temp-bar" style="width:0%;background:var(--accent-t);"></div>
            </div>
        </div>

        <div class="metric-card hum">
            <div class="card-header">
                <div class="card-label">Humidity</div>
                <div class="card-icon">💧</div>
            </div>
            <div class="sensor-ring-wrap">
                <svg class="ring-svg" viewBox="0 0 90 90">
                    <circle class="ring-track" cx="45" cy="45" r="38"/>
                    <circle class="ring-fill hum-ring" id="hum-ring" cx="45" cy="45" r="38"
                        stroke-dasharray="238.76" stroke-dashoffset="238.76"/>
                </svg>
                <div class="ring-center">
                    <div class="big-value" id="hum">--</div>
                    <div class="unit">%</div>
                    <div class="status-pill normal" id="hum-status">● Normal</div>
                </div>
            </div>
            <div class="bar-container">
                <div class="bar-fill" id="hum-bar" style="width:0%;background:var(--accent-h);"></div>
            </div>
        </div>

        <div class="metric-card stats">
            <div class="card-header">
                <div class="card-label">Session Statistics</div>
                <div class="card-icon">📊</div>
            </div>
            <div class="stats-rows">
                <div class="stats-row">
                    <span class="stats-row-label">Minimum</span>
                    <span class="stats-row-val" id="stat-min">--<span class="stats-unit">°C</span></span>
                </div>
                <div class="stats-row">
                    <span class="stats-row-label">Maximum</span>
                    <span class="stats-row-val" id="stat-max">--<span class="stats-unit">°C</span></span>
                </div>
                <div class="stats-row">
                    <span class="stats-row-label">Average</span>
                    <span class="stats-row-val" id="stat-avg">--<span class="stats-unit">°C</span></span>
                </div>
            </div>
        </div>

    </div>

    <div class="alert-banner" id="alert">
        <div class="alert-icon">⚠️</div>
        <div class="alert-text">
            <div class="alert-title">Unsafe Environmental Conditions Detected</div>
            <div class="alert-sub" id="alert-sub">Threshold exceeded — verify sensor readings</div>
        </div>
    </div>

    <div class="section-label">Real-Time Trend</div>

    <div class="chart-card">
        <div class="chart-top">
            <div class="chart-title">Delta from Baseline</div>
            <div class="chart-legends">
                <div class="legend-item">
                    <div class="legend-dot" style="background:var(--accent-t)"></div>
                    Temp Δ
                </div>
                <div class="legend-item">
                    <div class="legend-dot" style="background:var(--accent-h)"></div>
                    Humidity Δ
                </div>
            </div>
        </div>
        <div class="chart-wrap">
            <canvas id="chart"></canvas>
        </div>
    </div>

    <a class="download-btn" href="/download">
        ↓ &nbsp; Export CSV Log
    </a>

    <footer class="footer">
        <div class="footer-text">EnviroSense v2.0 — Mock Mode</div>
        <div class="footer-text" id="sample-count">Samples: 0</div>
    </footer>

</div>

<script>
const CIRC = 238.76;
let baseTemp = null, baseHum = null, sampleCount = 0;

function setRing(id, val, min, max) {
    const pct = Math.min(Math.max((val - min) / (max - min), 0), 1);
    const offset = CIRC * (1 - pct);
    document.getElementById(id).style.strokeDashoffset = offset;
}

function setBar(id, val, max) {
    const pct = Math.min((val / max) * 100, 100);
    document.getElementById(id).style.width = pct + '%';
}

function setStatus(id, isHigh, highLabel, normalLabel) {
    const el = document.getElementById(id);
    if (isHigh) {
        el.className = 'status-pill high';
        el.textContent = '● ' + highLabel;
    } else {
        el.className = 'status-pill normal';
        el.textContent = '● ' + normalLabel;
    }
}

function updateClock() {
    const now = new Date();
    document.getElementById('clock').textContent =
        now.toLocaleTimeString('en-GB', { hour12: false });
}
setInterval(updateClock, 1000);
updateClock();

const ctx = document.getElementById('chart').getContext('2d');

const gradT = ctx.createLinearGradient(0, 0, 0, 280);
gradT.addColorStop(0, 'rgba(255,107,53,0.3)');
gradT.addColorStop(1, 'rgba(255,107,53,0)');

const gradH = ctx.createLinearGradient(0, 0, 0, 280);
gradH.addColorStop(0, 'rgba(0,212,255,0.25)');
gradH.addColorStop(1, 'rgba(0,212,255,0)');

const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [
            {
                label: 'Temp Δ',
                data: [],
                borderColor: '#ff6b35',
                backgroundColor: gradT,
                tension: 0.4,
                fill: true,
                pointRadius: 0,
                pointHoverRadius: 5,
                pointHoverBackgroundColor: '#ff6b35',
                borderWidth: 2
            },
            {
                label: 'Humidity Δ',
                data: [],
                borderColor: '#00d4ff',
                backgroundColor: gradH,
                tension: 0.4,
                fill: true,
                pointRadius: 0,
                pointHoverRadius: 5,
                pointHoverBackgroundColor: '#00d4ff',
                borderWidth: 2
            }
        ]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        animation: { duration: 300 },
        scales: {
            x: {
                ticks: { display: false },
                grid: { color: '#1e2d3d' },
                border: { color: '#1e2d3d' }
            },
            y: {
                ticks: {
                    color: '#3d5a74',
                    font: { family: 'DM Mono', size: 10 },
                    callback: v => (v >= 0 ? '+' : '') + v.toFixed(1)
                },
                grid: { color: '#1e2d3d' },
                border: { color: '#1e2d3d' }
            }
        },
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: '#111820',
                borderColor: '#1e2d3d',
                borderWidth: 1,
                titleColor: '#7a9bb5',
                bodyColor: '#e8f0fa',
                titleFont: { family: 'DM Mono', size: 10 },
                bodyFont: { family: 'Syne', size: 13, weight: '700' },
                padding: 12,
                callbacks: {
                    label: ctx => {
                        const v = ctx.parsed.y;
                        return ' ' + ctx.dataset.label + ':  ' + (v >= 0 ? '+' : '') + v.toFixed(2);
                    }
                }
            }
        }
    }
});

async function poll() {
    try {
        const res = await fetch('/data');
        const d = await res.json();

        const badge = document.getElementById('conn-badge');
        const connText = document.getElementById('conn-text');

        if (d.connected) {
            badge.className = 'conn-badge online';
            connText.textContent = 'Active';
        } else {
            badge.className = 'conn-badge offline';
            connText.textContent = 'Offline';
        }

        if (!d.connected) return;

        document.getElementById('temp').textContent = d.temp.toFixed(1);
        document.getElementById('hum').textContent = d.hum.toFixed(1);

        setRing('temp-ring', d.temp, 0, 60);
        setRing('hum-ring', d.hum, 0, 100);
        setBar('temp-bar', d.temp, 60);
        setBar('hum-bar', d.hum, 100);

        setStatus('temp-status', d.temp > 30, 'High Temp', 'Normal');
        setStatus('hum-status', d.hum > 70, 'High Humidity', 'Normal');

        document.getElementById('stat-min').innerHTML = d.min + '<span class="stats-unit">°C</span>';
        document.getElementById('stat-max').innerHTML = d.max + '<span class="stats-unit">°C</span>';
        document.getElementById('stat-avg').innerHTML = d.avg + '<span class="stats-unit">°C</span>';

        const alertEl = document.getElementById('alert');
        const alertSub = document.getElementById('alert-sub');
        if (d.temp > 30 || d.hum > 70) {
            alertEl.style.display = 'flex';
            const msgs = [];
            if (d.temp > 30) msgs.push('Temp: ' + d.temp.toFixed(1) + '°C > 30°C');
            if (d.hum > 70) msgs.push('Humidity: ' + d.hum.toFixed(1) + '% > 70%');
            alertSub.textContent = msgs.join('  ·  ');
        } else {
            alertEl.style.display = 'none';
        }

        if (baseTemp === null) { baseTemp = d.temp; baseHum = d.hum; }
        const now = new Date().toLocaleTimeString('en-GB', { hour12: false });
        chart.data.labels.push(now);
        chart.data.datasets[0].data.push(+(d.temp - baseTemp).toFixed(2));
        chart.data.datasets[1].data.push(+(d.hum - baseHum).toFixed(2));

        if (chart.data.labels.length > 30) {
            chart.data.labels.shift();
            chart.data.datasets[0].data.shift();
            chart.data.datasets[1].data.shift();
        }
        chart.update();

        sampleCount++;
        document.getElementById('sample-count').textContent = 'Samples: ' + sampleCount;

    } catch(e) {
        document.getElementById('conn-badge').className = 'conn-badge offline';
        document.getElementById('conn-text').textContent = 'Error';
    }
}

poll();
setInterval(poll, 1000);
</script>

</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(html)

@app.route('/download')
def download():
    return send_file(file_path, as_attachment=True)

@app.route('/data')
def data():
    temp, hum = get_mock_readings()

    temps.append(temp)
    hums.append(hum)

    current_time = time.strftime("%H:%M:%S")
    with open(file_path, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([current_time, temp, hum])

    avg = round(sum(temps) / len(temps), 2)

    print("----------------------")
    print(f"Temperature: {temp} °C")
    print(f"Humidity: {hum} %")

    return jsonify({
        "connected": True,
        "temp": temp,
        "hum": hum,
        "min": round(min(temps), 2),
        "max": round(max(temps), 2),
        "avg": avg
    })

if __name__ == '__main__':
    app.run(debug=True)
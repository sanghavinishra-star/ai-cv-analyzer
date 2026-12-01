/**
 * System Design Studio & Distributed Simulation Visualizer
 * Manages microservice node state, packet animation, and real-time load benchmarking.
 */

class SystemDesignStudio {
    constructor() {
        this.architectureData = null;
        this.isSimulating = false;
        this.init();
    }

    async init() {
        this.bindEvents();
        await this.loadArchitectureSpec();
    }

    bindEvents() {
        const qpsSlider = document.getElementById('sim-qps-slider');
        const qpsDisplay = document.getElementById('sim-qps-val');
        if (qpsSlider && qpsDisplay) {
            qpsSlider.addEventListener('input', (e) => {
                qpsDisplay.textContent = `${e.target.value} QPS`;
            });
        }

        const workersSlider = document.getElementById('sim-workers-slider');
        const workersDisplay = document.getElementById('sim-workers-val');
        if (workersSlider && workersDisplay) {
            workersSlider.addEventListener('input', (e) => {
                workersDisplay.textContent = `${e.target.value} Pods`;
            });
        }

        const simBtn = document.getElementById('btn-run-simulation');
        if (simBtn) {
            simBtn.addEventListener('click', () => this.runSimulation());
        }
    }

    async loadArchitectureSpec() {
        try {
            const res = await fetch('/api/v1/system-design/architecture');
            if (!res.ok) throw new Error('Failed to load architecture data');
            this.architectureData = await res.json();
            this.renderNodes(this.architectureData.nodes);
            this.renderWhitepaper(this.architectureData.whitepaper);
        } catch (err) {
            console.error('Error loading architecture:', err);
        }
    }

    renderNodes(nodes) {
        const container = document.getElementById('system-nodes-grid');
        if (!container) return;

        const categoryIcons = {
            'Gateway': `<svg class="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 15a4 4 0 004 4h9a5 5 0 10-.1-9.999 5.002 5.002 0 00-9.78 2.096A4.001 4.001 0 003 15z"></path></svg>`,
            'Queue': `<svg class="w-5 h-5 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>`,
            'Worker': `<svg class="w-5 h-5 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>`,
            'Storage': `<svg class="w-5 h-5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"></path></svg>`,
            'Cache': `<svg class="w-5 h-5 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>`,
            'AI Engine': `<svg class="w-5 h-5 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path></svg>`
        };

        container.innerHTML = nodes.map(node => `
            <div id="node-${node.id}" class="node-card glass-panel rounded-xl p-4 transition-all duration-300 relative border border-slate-700/60 hover:border-indigo-500/50">
                <div class="flex items-center justify-between mb-2">
                    <div class="flex items-center space-x-2">
                        <div class="p-2 rounded-lg bg-slate-800/80 border border-slate-700">
                            ${categoryIcons[node.category] || categoryIcons['Gateway']}
                        </div>
                        <div>
                            <h4 class="text-sm font-semibold text-white">${node.name}</h4>
                            <span class="text-xs text-indigo-400 font-mono">${node.technology}</span>
                        </div>
                    </div>
                    <span class="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-emerald-950 text-emerald-300 border border-emerald-800/60">
                        <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 mr-1 animate-pulse"></span> ONLINE
                    </span>
                </div>
                <p class="text-xs text-slate-400 leading-relaxed mb-3">${node.description}</p>
                <div class="flex items-center justify-between text-[11px] text-slate-500 border-t border-slate-800 pt-2 font-mono">
                    <span>Base Latency: ~${node.typical_latency_ms}ms</span>
                    <span class="text-slate-400">${node.scalability_type}</span>
                </div>
            </div>
        `).join('');
    }

    async runSimulation() {
        if (this.isSimulating) return;
        this.isSimulating = true;

        const qps = parseInt(document.getElementById('sim-qps-slider')?.value || '250', 10);
        const workers = parseInt(document.getElementById('sim-workers-slider')?.value || '8', 10);
        const cacheEnabled = document.getElementById('sim-cache-toggle')?.checked ?? true;
        const simBtn = document.getElementById('btn-run-simulation');

        if (simBtn) {
            simBtn.disabled = true;
            simBtn.innerHTML = `
                <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white inline-block" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Streaming Distributed Trace...
            `;
        }

        try {
            const res = await fetch('/api/v1/system-design/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    qps: qps,
                    cache_enabled: cacheEnabled,
                    worker_pool_size: workers,
                    doc_format: 'pdf'
                })
            });

            if (!res.ok) throw new Error('Simulation failed');
            const result = await res.json();

            // Animate trace through the nodes
            await this.animateTraceHops(result.pipeline_trace);

            // Render trace details & live benchmark metrics
            this.renderSimulationResults(result);

        } catch (err) {
            console.error('Simulation error:', err);
            alert('Failed to run simulation. Please ensure server is running.');
        } finally {
            this.isSimulating = false;
            if (simBtn) {
                simBtn.disabled = false;
                simBtn.innerHTML = `
                    <svg class="w-4 h-4 mr-2 inline-block text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                    Run Request Simulation
                `;
            }
        }
    }

    async animateTraceHops(hops) {
        const traceContainer = document.getElementById('live-trace-timeline');
        if (traceContainer) traceContainer.innerHTML = '';

        // Reset all node highlights
        document.querySelectorAll('.node-card').forEach(n => {
            n.classList.remove('animating-node', 'glow-cyan', 'glow-indigo');
        });

        for (let i = 0; i < hops.length; i++) {
            const hop = hops[i];
            
            // Map hop name to node id if applicable
            let targetCard = null;
            if (hop.target_node.includes('Cloudflare')) targetCard = document.getElementById('node-edge_gateway');
            else if (hop.target_node.includes('Gateway')) targetCard = document.getElementById('node-api_gateway');
            else if (hop.target_node.includes('S3')) targetCard = document.getElementById('node-object_storage');
            else if (hop.target_node.includes('Kafka') || hop.target_node.includes('Broker')) targetCard = document.getElementById('node-message_broker');
            else if (hop.target_node.includes('Worker')) targetCard = document.getElementById('node-parser_workers');
            else if (hop.target_node.includes('Vector') || hop.target_node.includes('pgvector')) targetCard = document.getElementById('node-vector_db');
            else if (hop.target_node.includes('Anomaly') || hop.target_node.includes('Scorer')) targetCard = document.getElementById('node-ai_scoring_engine');
            else if (hop.target_node.includes('Redis')) targetCard = document.getElementById('node-redis_cache');
            else if (hop.target_node.includes('PostgreSQL')) targetCard = document.getElementById('node-postgres_db');
            else if (hop.target_node.includes('Notification')) targetCard = document.getElementById('node-realtime_stream');

            if (targetCard) {
                targetCard.classList.add('animating-node', 'glow-cyan');
            }

            // Append hop to live timeline
            if (traceContainer) {
                const hopRow = document.createElement('div');
                hopRow.className = 'flex items-start space-x-3 p-2.5 rounded-lg bg-slate-900/80 border border-slate-800 text-xs font-mono transition-all animate-fade-in';
                hopRow.innerHTML = `
                    <div class="px-2 py-0.5 rounded bg-indigo-900/60 text-indigo-300 font-bold">#${hop.step_number}</div>
                    <div class="flex-1">
                        <div class="flex items-center justify-between text-slate-300">
                            <span class="font-semibold text-white">${hop.source_node} &rarr; <span class="text-cyan-400">${hop.target_node}</span></span>
                            <span class="text-emerald-400 font-bold">+${hop.latency_ms} ms</span>
                        </div>
                        <p class="text-slate-400 text-[11px] mt-0.5">${hop.description}</p>
                        <div class="text-[10px] text-slate-500 mt-1 flex items-center space-x-2">
                            <span class="text-indigo-400">[Protocol: ${hop.protocol}]</span>
                            <span>Payload: ${hop.data_payload}</span>
                        </div>
                    </div>
                `;
                traceContainer.appendChild(hopRow);
                traceContainer.scrollTop = traceContainer.scrollHeight;
            }

            // Brief delay to create real-time animated flow
            await new Promise(r => setTimeout(r, 220));

            if (targetCard) {
                targetCard.classList.remove('animating-node');
            }
        }
    }

    renderSimulationResults(result) {
        const m = result.system_metrics;

        // Metric Counters
        const p50El = document.getElementById('metric-p50');
        const p95El = document.getElementById('metric-p95');
        const p99El = document.getElementById('metric-p99');
        const hitRateEl = document.getElementById('metric-cache-hit');
        const cpuEl = document.getElementById('metric-cpu');
        const queueEl = document.getElementById('metric-queue');
        const bottleneckEl = document.getElementById('metric-bottleneck');
        const mitigationEl = document.getElementById('metric-mitigation');

        if (p50El) p50El.textContent = `${m.p50_latency_ms} ms`;
        if (p95El) p95El.textContent = `${m.p95_latency_ms} ms`;
        if (p99El) p99El.textContent = `${m.p99_latency_ms} ms`;
        if (hitRateEl) hitRateEl.textContent = `${m.cache_hit_rate_pct}%`;
        if (cpuEl) cpuEl.textContent = `${m.cpu_utilization_pct}%`;
        if (queueEl) queueEl.textContent = `${m.queue_backpressure_count} msgs`;
        if (bottleneckEl) bottleneckEl.textContent = m.bottleneck_component;
        if (mitigationEl) mitigationEl.textContent = m.bottleneck_mitigation;

        // Update total latency badge
        const totalBadge = document.getElementById('sim-total-latency');
        if (totalBadge) {
            totalBadge.textContent = `${result.total_pipeline_latency_ms} ms (${result.cache_hit ? 'Warm Cache Hit' : 'Cold Pipeline Processing'})`;
            totalBadge.className = result.cache_hit 
                ? 'px-3 py-1 rounded-full text-xs font-semibold bg-emerald-950 text-emerald-300 border border-emerald-800'
                : 'px-3 py-1 rounded-full text-xs font-semibold bg-indigo-950 text-indigo-300 border border-indigo-800';
        }
    }

    renderWhitepaper(wp) {
        if (!wp) return;
        const container = document.getElementById('whitepaper-content');
        if (!container) return;

        container.innerHTML = `
            <div class="space-y-6">
                <div>
                    <h3 class="text-base font-bold text-white mb-2">${wp.title}</h3>
                    <p class="text-xs text-slate-300 leading-relaxed">${wp.abstract}</p>
                </div>

                <!-- Architectural Trade-offs -->
                <div>
                    <h4 class="text-xs font-semibold uppercase tracking-wider text-indigo-400 mb-3">Key Architectural Trade-Offs & Decisions</h4>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
                        ${wp.tradeoffs.map(t => `
                            <div class="p-3 rounded-lg bg-slate-900/90 border border-slate-800">
                                <h5 class="text-xs font-bold text-white mb-1">${t.decision}</h5>
                                <p class="text-[11px] text-slate-400 leading-relaxed">${t.tradeoff}</p>
                            </div>
                        `).join('')}
                    </div>
                </div>

                <!-- Failure Scenarios & High Availability -->
                <div>
                    <h4 class="text-xs font-semibold uppercase tracking-wider text-rose-400 mb-3">Failure Scenarios & Resilience Mitigation</h4>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
                        ${wp.failure_scenarios_and_resilience.map(f => `
                            <div class="p-3 rounded-lg bg-slate-900/90 border border-slate-800">
                                <h5 class="text-xs font-bold text-rose-300 mb-1">&bull; ${f.scenario}</h5>
                                <p class="text-[11px] text-slate-400 leading-relaxed">${f.resilience}</p>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        `;
    }
}

// Global initialization
window.systemDesignStudio = new SystemDesignStudio();

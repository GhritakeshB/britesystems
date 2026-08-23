function switchTab(tabId) {
  document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
  
  event.currentTarget.classList.add('active');
  document.getElementById('tab-' + tabId).classList.add('active');
}

document.addEventListener('DOMContentLoaded', () => {
  fetchSummary();
  fetchClosureAnalysis();
  fetchReconciliation();
  fetchQuestions();
});

function fetchSummary() {
  fetch('/api/summary')
    .then(res => res.json())
    .then(data => {
      document.getElementById('kpi-cases').innerText = data.unique_reconciled_cases.toLocaleString();
      document.getElementById('kpi-median').innerText = data.median_closure_days + ' days';
      document.getElementById('kpi-dq').innerText = data.overall_dq_score + '/100';
      document.getElementById('kpi-conflicts').innerText = data.total_conflicts_resolved;
    });
}

function fetchClosureAnalysis() {
  fetch('/api/closure-analysis')
    .then(res => res.json())
    .then(data => {
      const months = data.monthly.map(d => d.year_month);
      const medians = data.monthly.map(d => d.median);
      
      const traceExec = {
        x: months,
        y: medians,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Median Closure Days',
        line: { color: '#38bdf8', width: 3 },
        marker: { size: 6 }
      };
      
      const layoutExec = {
        title: { text: 'Monthly Median Case Closure Time Drift (2021 - 2026)', font: { color: '#f8fafc' } },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        xaxis: { gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } },
        yaxis: { title: 'Days', gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } },
        shapes: [{
          type: 'line',
          x0: '2023-07',
          x1: '2023-07',
          y0: 0,
          y1: Math.max(...medians) + 10,
          line: { color: '#f43f5e', width: 2, dash: 'dash' }
        }],
        annotations: [{
          x: '2023-07',
          y: Math.max(...medians) + 5,
          text: 'Drift Start (Q3 2023)',
          showarrow: true,
          arrowhead: 2,
          arrowcolor: '#f43f5e',
          font: { color: '#f43f5e' }
        }]
      };
      
      Plotly.newPlot('chart-exec-trend', [traceExec], layoutExec);
      
      // District chart
      const districtGroups = {};
      data.district_trend.forEach(d => {
        if (!districtGroups[d.district_office]) districtGroups[d.district_office] = { x: [], y: [] };
        districtGroups[d.district_office].x.push(d.year_month);
        districtGroups[d.district_office].y.push(d.closure_days);
      });
      
      const distTraces = Object.keys(districtGroups).map(dist => ({
        x: districtGroups[dist].x,
        y: districtGroups[dist].y,
        type: 'scatter',
        mode: 'lines',
        name: dist
      }));
      
      Plotly.newPlot('chart-district-drift', distTraces, {
        title: { text: 'Median Closure Time by District', font: { color: '#f8fafc' } },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        xaxis: { gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } },
        yaxis: { gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } },
        legend: { font: { color: '#94a3b8' } }
      });
      
      // Category Bar
      const cats = data.category_summary.map(c => c.case_category);
      const catMedians = data.category_summary.map(c => c.median);
      
      Plotly.newPlot('chart-category-drift', [{
        x: cats,
        y: catMedians,
        type: 'bar',
        marker: { color: '#6366f1' }
      }], {
        title: { text: 'Median Closure Time by Case Category', font: { color: '#f8fafc' } },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        xaxis: { gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } },
        yaxis: { gridcolor: 'rgba(255,255,255,0.08)', tickfont: { color: '#94a3b8' } }
      });
    });
}

function fetchReconciliation() {
  fetch('/api/reconciliation')
    .then(res => res.json())
    .then(data => {
      const tbody = document.getElementById('conflicts-table-body');
      tbody.innerHTML = data.conflicts.map(c => `
        <tr>
          <td><strong>${c.case_id}</strong></td>
          <td>${c.field_name}</td>
          <td style="color: #f43f5e">${c.original_value || '<em>empty</em>'}</td>
          <td style="color: #38bdf8">${c.supplementary_value || '<em>empty</em>'}</td>
          <td style="color: #34d399"><strong>${c.chosen_value}</strong></td>
          <td>${c.reason}</td>
        </tr>
      `).join('');
    });
}

function fetchQuestions() {
  fetch('/api/questions')
    .then(res => res.json())
    .then(data => {
      const container = document.getElementById('questions-cards');
      container.innerHTML = data.questions.map(q => `
        <div class="q-card">
          <div class="q-header">
            <span class="q-title">${q.question_id}: ${q.title}</span>
            <span class="badge ${q.verdict.split(' ')[0]}">${q.verdict}</span>
          </div>
          <p><strong>Business Answer:</strong> ${q.conclusion}</p>
          <br>
          <p><strong>Data Coverage & Limitations:</strong> ${q.data_coverage.districts_covered} (${q.data_coverage.time_period}). ${q.data_coverage.missing_data_limitation || ''}</p>
          <br>
          <p><strong>Confidence:</strong> ${q.confidence} — ${q.why}</p>
        </div>
      `).join('');
    });
}

'use client';

import { useEffect, useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000/api';

export default function HomePage() {
  const [frameworks, setFrameworks] = useState<any[]>([]);
  const [name, setName] = useState('Fractions Internal');
  const [selectedFramework, setSelectedFramework] = useState<string>('');
  const [skills, setSkills] = useState<any[]>([]);

  async function loadFrameworks() {
    const res = await fetch(`${API}/frameworks`);
    setFrameworks(await res.json());
  }

  async function createFramework() {
    await fetch(`${API}/frameworks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, description: 'Internal authored framework' }),
    });
    loadFrameworks();
  }

  async function loadSkills(q = '') {
    const url = new URL(`${API}/skills`);
    if (q) url.searchParams.set('q', q);
    const res = await fetch(url.toString());
    setSkills(await res.json());
  }

  useEffect(() => {
    loadFrameworks();
    loadSkills();
  }, []);

  return (
    <main style={{ fontFamily: 'sans-serif', padding: 20 }}>
      <h1>Adaptive Learning Admin MVP</h1>
      <section>
        <h2>Frameworks</h2>
        <input value={name} onChange={(e) => setName(e.target.value)} />
        <button onClick={createFramework}>Create framework</button>
        <ul>
          {frameworks.map((f) => (
            <li key={f.id}>
              <button onClick={() => setSelectedFramework(f.id)}>{f.name}</button> ({f.status})
            </li>
          ))}
        </ul>
        <p>Selected framework: {selectedFramework || 'none'}</p>
      </section>

      <section>
        <h2>Skill Explorer</h2>
        <button onClick={() => loadSkills()}>Refresh skills</button>
        <table border={1} cellPadding={4}>
          <thead>
            <tr><th>ID</th><th>Title</th><th>Type</th><th>Status</th></tr>
          </thead>
          <tbody>
            {skills.map((s) => (
              <tr key={s.id}><td>{s.id}</td><td>{s.title}</td><td>{s.skill_type}</td><td>{s.status}</td></tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2>Diagnostics / Learner / Recommendations</h2>
        <p>Use backend endpoints directly for: graph diagnostics, learner profile, and recommendation traces.</p>
      </section>
    </main>
  );
}

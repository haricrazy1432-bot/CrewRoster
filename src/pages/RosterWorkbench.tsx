import React, { useState, useEffect } from 'react';
import api from '../lib/api';
import CalendarRoster from '../components/CalendarRoster';
import ConflictsPanel from '../components/ConflictsPanel';
import DisruptionsFeed from '../components/DisruptionsFeed';

export default function RosterWorkbench() {
  const [start, setStart] = useState<string>('2025-09-10');
  const [end, setEnd] = useState<string>('2025-09-11');
  const [events, setEvents] = useState<any[]>([]);
  const [conflicts, setConflicts] = useState<any[]>([]);
  const [disruptions, setDisruptions] = useState<any[]>([]);

  // Load previous roster from localStorage (if any)
  useEffect(() => {
    const savedRoster = localStorage.getItem('lastRoster');
    if (savedRoster) {
      setEvents(JSON.parse(savedRoster));
    }
    loadDisruptions();
  }, []);

  const loadRoster = async () => {
    try {
      const { data } = await api.post('/api/roster/generate', { start, end });
      const mapped = data.map((x: any) => ({
        title: `Flight ${x.FlightID} • Crew ${x.CrewID} (${x.Role})`,
        start: x.RosterStartDate,
        end: x.RosterEndDate,
      }));
      setEvents(mapped);
      // Save the roster so it persists when navigating away
      localStorage.setItem('lastRoster', JSON.stringify(mapped));
    } catch (err) {
      console.error('Error loading roster:', err);
    }
  };

  const loadDisruptions = async () => {
    try {
      const { data } = await api.get('/api/disruptions');
      setDisruptions(data);
    } catch (err) {
      console.error('Error loading disruptions:', err);
    }
  };

  return (
    <div className="p-4 grid grid-cols-12 gap-4">
      <div className="col-span-9 space-y-3">
        <div className="flex items-center gap-2">
          <input
            type="date"
            value={start}
            onChange={(e) => setStart(e.target.value)}
            className="border px-2 py-1 rounded"
          />
          <input
            type="date"
            value={end}
            onChange={(e) => setEnd(e.target.value)}
            className="border px-2 py-1 rounded"
          />
          <button
            onClick={loadRoster}
            className="px-3 py-1.5 rounded bg-black text-white"
          >
            Generate
          </button>
        </div>
        <CalendarRoster events={events} />
      </div>
      <div className="col-span-3 space-y-3">
        <ConflictsPanel items={conflicts} onSelect={() => {}} />
        <DisruptionsFeed items={disruptions} />
      </div>
    </div>
  );
}

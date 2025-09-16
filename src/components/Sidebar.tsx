import React, { useState } from "react";
import { cn } from "../lib/utils";
import { ChevronLeftIcon, ChevronRightIcon } from "lucide-react";

export default function Sidebar({
  view,
  setView,
}: {
  view: string;
  setView: (v: string) => void;
}) {
  const [isOpen, setIsOpen] = useState(true);

  const Item = ({ id, label }: { id: string; label: string }) => (
    <button
      onClick={() => setView(id)}
      className={cn(
        "w-full text-left px-4 py-2 rounded hover:bg-slate-100",
        view === id && "bg-slate-200 font-semibold",
        !isOpen && "hidden" // <-- hide items when collapsed
      )}
    >
      {label}
    </button>
  );

  return (
    <div
      className={`h-full border-r p-3 space-y-2 transition-all duration-300 ${
        isOpen ? "w-64" : "w-16"
      }`}
    >
      {/* Toggle Button */}
      <div className="flex justify-end mb-2">
        <button
          className="p-1 hover:bg-slate-200 rounded"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? <ChevronLeftIcon /> : <ChevronRightIcon />}
        </button>
      </div>

      {/* Menu header */}
      {isOpen && (
        <div className="text-lg font-semibold mb-2 transition-all duration-300">
          Menu
        </div>
      )}

      {/* Sidebar items */}
      <Item id="dashboard" label="Dashboard" />
      <Item id="workbench" label="Roster Workbench" />
      <Item id="crew" label="Crew Self-Service" />
      <Item id="reports" label="Manager Reports" />
    </div>
  );
}

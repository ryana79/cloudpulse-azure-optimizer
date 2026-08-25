export type CostPoint = {
  date: string;
  cost: number;
};

export type DatedRecord = {
  date: string;
};

const MS_PER_DAY = 86_400_000;

function parseDay(value: string): Date {
  const [year, month, day] = value.slice(0, 10).split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day));
}

function formatDay(value: Date): string {
  return value.toISOString().slice(0, 10);
}

function utcToday(now = new Date()): Date {
  return new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
}

export function demoWindowOffsetDays(points: CostPoint[], now = new Date()): number {
  if (points.length === 0) {
    return 0;
  }
  const newest = points.reduce((latest, point) => (point.date > latest ? point.date : latest), points[0].date);
  return Math.round((utcToday(now).getTime() - parseDay(newest).getTime()) / MS_PER_DAY);
}

export function shiftDatedRecords<T extends DatedRecord>(items: T[], offsetDays: number): T[] {
  if (offsetDays === 0) {
    return items;
  }
  return items.map((item) => ({
    ...item,
    date: formatDay(new Date(parseDay(item.date).getTime() + offsetDays * MS_PER_DAY)),
  }));
}

export function costTotal30d(points: CostPoint[], now = new Date()): number {
  const cutoff = utcToday(now);
  cutoff.setUTCDate(cutoff.getUTCDate() - 30);
  const cutoffKey = formatDay(cutoff);
  return points.reduce((total, point) => (point.date >= cutoffKey ? total + point.cost : total), 0);
}

export function alignDemoCostWindow(points: CostPoint[], now = new Date()): {
  points: CostPoint[];
  offsetDays: number;
  costTotal30d: number;
} {
  const offsetDays = demoWindowOffsetDays(points, now);
  const aligned = shiftDatedRecords(points, offsetDays);
  return {
    points: aligned,
    offsetDays,
    costTotal30d: costTotal30d(aligned, now),
  };
}

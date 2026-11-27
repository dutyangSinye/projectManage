/** Asia/Shanghai 业务时间与日期工具（从 App.vue 抽取）。 */

export const APPLICATION_TIME_ZONE = "Asia/Shanghai";

const dateTimeParts = new Intl.DateTimeFormat("en-US", {
  timeZone: APPLICATION_TIME_ZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
  hour12: false,
});
const dateParts = new Intl.DateTimeFormat("en-US", {
  timeZone: APPLICATION_TIME_ZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

export const formatApplicationParts = (
  formatter: Intl.DateTimeFormat,
  value: Date = new Date(),
) =>
  Object.fromEntries(
    formatter.formatToParts(value).map(({ type, value: part }) => [type, part]),
  );

export const applicationDate = (value: Date = new Date()) => {
  const parts = formatApplicationParts(dateParts, value);
  return `${parts.year}-${parts.month}-${parts.day}`;
};

export const applicationTime = (value: Date = new Date()) => {
  const parts = formatApplicationParts(dateTimeParts, value);
  return `${parts.hour}:${parts.minute}`;
};

export const parseApplicationDateTime = (value: string) => {
  const normalized = value.trim().replace(" ", "T");
  if (!/[zZ]|[+-]\d{2}:?\d{2}$/.test(normalized)) {
    return new Date(`${normalized}+08:00`);
  }
  return new Date(normalized);
};

export const formatDateTimeParts = (value: Date) =>
  formatApplicationParts(dateTimeParts, value);

import { PieChart, Pie } from "recharts";
export default function Ring({
  data,
}: {
  data: { name: string; value: number; fill: string }[];
}) {
  return (
    <div aria-hidden="true">
      <PieChart width={146} height={146}>
        <Pie
          data={data}
          dataKey="value"
          innerRadius={45}
          outerRadius={68}
          isAnimationActive={false}
          startAngle={90}
          endAngle={-270}
        />
      </PieChart>
    </div>
  );
}

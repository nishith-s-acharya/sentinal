import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { Clock } from "lucide-react";

export function FrequencyChart() {
    const [data, setData] = useState<{ hour: string; count: number }[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch('/hive_results.json')
            .then(res => res.json())
            .then(jsonData => {
                if (jsonData.time_stats) {
                    // Ensure we have data for all 24 hours ? Or just show what we have.
                    // The hive query returns just hours with activity.
                    // Let's sort it.
                    const sorted = jsonData.time_stats
                        .map((item: any) => ({ hour: `${item.key}:00`, count: item.value }))
                        .sort((a: any, b: any) => parseInt(a.hour) - parseInt(b.hour));
                    setData(sorted);
                }
            })
            .catch(err => console.error("Failed to fetch time stats:", err))
            .finally(() => setLoading(false));
    }, []);

    return (
        <Card className="col-span-full border bg-card/80 backdrop-blur-sm">
            <CardHeader className="pb-4">
                <CardTitle className="flex items-center gap-2 text-foreground font-semibold">
                    <Clock className="h-4 w-4 text-primary" />
                    Attack Frequency by Hour (UTC)
                </CardTitle>
            </CardHeader>
            <CardContent>
                <div className="h-[250px] w-full">
                    {loading ? (
                        <div className="h-full flex items-center justify-center text-muted-foreground animate-pulse">
                            Loading frequency data...
                        </div>
                    ) : data.length === 0 ? (
                        <div className="h-full flex items-center justify-center text-muted-foreground">
                            No temporal data available. Run analysis first.
                        </div>
                    ) : (
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data}>
                                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                                <XAxis
                                    dataKey="hour"
                                    stroke="hsl(var(--muted-foreground))"
                                    tick={{ fontSize: 12 }}
                                    axisLine={{ stroke: 'hsl(var(--border))' }}
                                />
                                <YAxis
                                    stroke="hsl(var(--muted-foreground))"
                                    tick={{ fontSize: 12 }}
                                    axisLine={{ stroke: 'hsl(var(--border))' }}
                                />
                                <Tooltip
                                    cursor={{ fill: 'hsl(var(--muted)/0.2)' }}
                                    contentStyle={{
                                        backgroundColor: 'hsl(var(--card))',
                                        border: '1px solid hsl(var(--border))',
                                        borderRadius: '8px',
                                    }}
                                    labelStyle={{ color: 'hsl(var(--foreground))' }}
                                />
                                <Bar
                                    dataKey="count"
                                    fill="hsl(var(--primary))"
                                    name="Attacks"
                                    radius={[4, 4, 0, 0]}
                                />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </div>
            </CardContent>
        </Card>
    );
}

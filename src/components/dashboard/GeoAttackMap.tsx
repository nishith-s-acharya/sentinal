import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { generateGeoData } from "@/lib/mock-data";
import { useMemo, useState, useEffect } from "react";
import { Globe, MapPin } from "lucide-react";

export function GeoAttackMap() {
  const [geoData, setGeoData] = useState<{ country: string; attacks: number }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/hive_results.json')
      .then(res => res.json())
      .then(data => {
        if (data.country_stats) {
          const formatted = data.country_stats.map((item: any) => ({
            country: item.key,
            attacks: item.value
          }));
          setGeoData(formatted);
        }
      })
      .catch(err => console.error("Failed to load Hive data:", err))
      .finally(() => setLoading(false));
  }, []);

  const maxAttacks = Math.max(...geoData.map(d => d.attacks), 1);

  return (
    <Card className="col-span-full lg:col-span-1 border bg-card/80 backdrop-blur-sm">
      <CardHeader className="pb-4">
        <CardTitle className="flex items-center gap-2 text-foreground">
          <Globe className="h-5 w-5 text-primary" />
          Top Attack Origins
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {loading ? (
            <div className="text-sm text-muted-foreground animate-pulse">Loading analytics...</div>
          ) : geoData.length === 0 ? (
            <div className="text-sm text-muted-foreground">No data available</div>
          ) : (
            geoData.slice(0, 8).map((item, index) => (
              <div
                key={item.country}
                className="space-y-2 animate-fade-in"
                style={{ animationDelay: `${index * 100}ms` }}
              >
                <div className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2 text-foreground">
                    <MapPin className="h-3 w-3 text-destructive" />
                    {item.country}
                  </span>
                  <span className="font-mono text-muted-foreground">
                    {item.attacks.toLocaleString()}
                  </span>
                </div>
                <div className="relative">
                  <Progress
                    value={(item.attacks / maxAttacks) * 100}
                    className="h-2 bg-secondary"
                  />
                  <div
                    className="absolute inset-0 h-2 rounded-full opacity-50"
                    style={{
                      background: `linear-gradient(90deg, hsl(0, 85%, 55%) 0%, hsl(38, 92%, 50%) 100%)`,
                      width: `${(item.attacks / maxAttacks) * 100}%`,
                      filter: 'blur(4px)',
                    }}
                  />
                </div>
              </div>
            )))}
        </div>
      </CardContent>
    </Card>
  );
}

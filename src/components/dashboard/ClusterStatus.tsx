import { useState, useEffect } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Activity, Server, Database, Cpu, HardDrive, Wifi, WifiOff, RefreshCw } from "lucide-react";
import { cn } from "@/lib/utils";

interface ClusterNode {
  id: string;
  name: string;
  type: "namenode" | "datanode" | "resourcemanager";
  status: "online" | "offline" | "warning";
  cpu: number;
  memory: number;
  storage: number;
}

const ClusterStatus = () => {
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState<"online" | "offline" | "checking">("checking");
  const [lastChecked, setLastChecked] = useState<Date>(new Date());
  const [details, setDetails] = useState<any>(null);

  const checkStatus = async () => {
    setStatus("checking");
    try {
      const response = await fetch('/hive_results.json');
      if (response.ok) {
        const data = await response.json();
        setStatus("online");
        setDetails({
          nodes: "1 (Single Node)",
          job_type: "Hadoop Streaming + Hive",
          records: data.country_stats?.length + data.time_stats?.length || "Unknown"
        });
      } else {
        setStatus("offline");
      }
    } catch (e) {
      setStatus("offline");
    }
    setLastChecked(new Date());
  };

  useEffect(() => {
    checkStatus();
  }, []);

  const getStatusColor = (s: string) => {
    switch (s) {
      case "online": return "bg-success";
      case "offline": return "bg-destructive";
      default: return "bg-warning";
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Badge
          variant="outline"
          className="hidden lg:flex items-center gap-2 font-mono cursor-pointer hover:bg-muted/50 transition-colors border-border"
        >
          <Activity className={cn("h-3 w-3", status === "online" && "text-success")} />
          PIPELINE: {status.toUpperCase()}
          <span className={cn(
            "h-2 w-2 rounded-full animate-pulse",
            getStatusColor(status)
          )} />
        </Badge>
      </DialogTrigger>
      <DialogContent className="bg-card border-border">
        <DialogHeader>
          <DialogTitle className="flex items-center justify-between font-mono text-primary">
            <span className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              Data Pipeline Status
            </span>
            <Button
              variant="ghost"
              size="sm"
              onClick={checkStatus}
              className="font-mono text-xs gap-2"
            >
              <RefreshCw className={cn("h-4 w-4", status === "checking" && "animate-spin")} />
              Check
            </Button>
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4 mt-4">
          <div className="grid grid-cols-2 gap-4">
            <div className={cn(
              "border rounded-lg p-4 text-center",
              status === "online" ? "bg-success/10 border-success/30" : "bg-destructive/10 border-destructive/30"
            )}>
              <div className={cn(
                "text-2xl font-bold uppercase",
                status === "online" ? "text-success" : "text-destructive"
              )}>
                {status}
              </div>
              <div className="text-xs text-muted-foreground font-mono">System State</div>
            </div>
            <div className="border border-border rounded-lg p-4 text-center">
              <div className="text-2xl font-bold text-foreground">
                {details?.job_type || "N/A"}
              </div>
              <div className="text-xs text-muted-foreground font-mono">Architecture</div>
            </div>
          </div>

          {status === "offline" && (
            <div className="p-3 bg-destructive/10 border border-destructive/20 rounded text-sm text-destructive font-mono">
              Alert: Analysis results not found. Run 'npm run hadoop' to generate data.
            </div>
          )}

          <div className="text-xs text-muted-foreground font-mono text-center pt-4 border-t border-border/30">
            Last Health Check: {lastChecked.toLocaleTimeString()}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export { ClusterStatus };

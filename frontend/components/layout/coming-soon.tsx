import { Construction } from "lucide-react";

export function ComingSoon({
  module,
  phase,
}: {
  module: string;
  phase: string;
}) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-3 rounded-lg border border-dashed p-16 text-center text-muted-foreground">
      <Construction className="h-10 w-10" />
      <h2 className="text-lg font-semibold text-foreground">{module}</h2>
      <p className="max-w-md text-sm">
        This module is not yet built. It is planned for {phase} of the PG-HMP
        roadmap.
      </p>
    </div>
  );
}

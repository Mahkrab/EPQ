"""Add external timing and observation hooks around the unchanged upstream PBF step."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
p = root / "vendor/SPlisHSPlasH/Simulator/SimulatorBase.cpp"
s = p.read_text()
s = "#include <chrono>\n#include <cstdio>\n#include <cstdlib>\n" + s
anchor = '\tSTART_TIMING("SimStep");'
start = s.index(anchor, s.index("bool SimulatorBase::timeStepNoGUI()"))
s = s[:start] + s[start:].replace(
    anchor, "\tauto bench_start = std::chrono::steady_clock::now();\n" + anchor, 1
)
start = s.index(
    "\tSTOP_TIMING_AVG;", s.index("bool SimulatorBase::timeStepNoGUI()")
) + len("\tSTOP_TIMING_AVG;")
s = (
    s[:start]
    + """
    const double bench_seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-bench_start).count();
    static FILE* trace=std::getenv("PBF_TRACE")?std::fopen(std::getenv("PBF_TRACE"),"w"):nullptr;
    const double bench_t=TimeManager::getCurrent()->getTime();
    if(trace) std::fprintf(trace,"%.12g,%.12g,%.12g,%u\\n",bench_t,(double)TimeManager::getCurrent()->getTimeStepSize(),bench_seconds,sim->getFluidModel(0)->numActiveParticles());
    static FILE* frames=std::getenv("PBF_FRAMES")?std::fopen(std::getenv("PBF_FRAMES"),"wb"):nullptr;
    static double next_frame=0.0;
    if(frames && bench_t+1e-7>=next_frame){
        const uint64_t n=sim->getFluidModel(0)->numActiveParticles();
        std::fwrite(&bench_t,8,1,frames);std::fwrite(&n,8,1,frames);
        for(unsigned int i=0;i<n;i++){auto p=sim->getFluidModel(0)->getPosition(i);float xyz[3]={(float)p[0],(float)p[1],(float)p[2]};std::fwrite(xyz,12,1,frames);}
        next_frame+=1.0/60.0;
    }
"""
    + s[start:]
)
p.write_text(s)

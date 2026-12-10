/* PT1.2B.2B: local, bounded mGBA 0.10.5 core adapter.
 * Uses only the generated PT1 replay Lua; invoke via run_headless.py.
 * No memory writes, cheats, savestates, network or external BIOS.
 */
#include <mgba/core/core.h>
#include <mgba/core/scripting.h>
#include <mgba/internal/script/lua.h>
#include <mgba/script/context.h>
#include <mgba/core/log.h>
#include <mgba/internal/gba/gba.h>
#include <mgba/internal/gba/savedata.h>
#include <sys/stat.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <unistd.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>

static volatile sig_atomic_t stopped;
static int protocol_fd=-1;
static void interrupt(int sig) { (void)sig; stopped=1; }
struct Runner { struct mScriptContext *script; int crashed; };
static void frame_end(void *p) {
    struct Runner *r=p;
    mScriptContextTriggerCallback(r->script,"frame");
}
static void keys_read(void *p) {
    struct Runner *r=p;
    mScriptContextTriggerCallback(r->script,"keysRead");
}
static void crash(void *p) {
    struct Runner *r=p;
    r->crashed=1;
    mScriptContextTriggerCallback(r->script,"crashed");
}
/* One bounded write per record on a dedicated inherited pipe. No log output. */
static void protocol_record(const char *record) {
    size_t n=strlen(record);
    ssize_t w;
    do { w=write(protocol_fd,record,n); } while(w<0 && errno==EINTR);
    if(w!=(ssize_t)n) {
        fprintf(stderr,"PT1 protocol write failed\n");
        stopped=1;
    }
}
static void progress(const char *phase,int frames) {
    char record[64];
    snprintf(record,sizeof record,"PT1_PROGRESS %s %d\n",phase,frames);
    protocol_record(record);
}
static int exists(const char *p) { return access(p,F_OK)==0; }
static int number(const char *s,int lo,int hi) {
    char *end=NULL; long n=strtol(s,&end,10);
    return *s && end && !*end && n>=lo && n<=hi ? (int)n : -1;
}
int main(int argc,char **argv) {
    if(argc==2 && !strcmp(argv[1],"--version")) {
        printf("PT1 headless mGBA 0.10.5 source %s protocol 2\n",PT1_MGBA_COMMIT); return 0;
    }
    const char *fd_env=getenv("PT1_PROTOCOL_FD");
    char *fd_end=NULL;
    long fd=fd_env?strtol(fd_env,&fd_end,10):-1;
    struct stat protocol_stat;
    if(!fd_env || !*fd_env || !fd_end || *fd_end || fd<3 || fd>INT_MAX ||
       fstat((int)fd,&protocol_stat) || !S_ISFIFO(protocol_stat.st_mode) ||
       fcntl((int)fd,F_GETFL)<0 || (fcntl((int)fd,F_GETFL)&O_ACCMODE)!=O_WRONLY) {
        fprintf(stderr,"PT1 protocol pipe required; use run_headless.py\n");
        return 2;
    }
    protocol_fd=(int)fd;
    signal(SIGPIPE,SIG_IGN);
    int flash=argc==5 && !strcmp(argv[4],"--flash-fixture");
    if(argc!=4 && !flash) {
        fprintf(stderr,"usage: pt1-headless disposable-basename.gba boot-frames replay-frame-budget [--flash-fixture]\n");return 2;
    }
    int boot=number(argv[2],0,1200), budget=number(argv[3],1,36000);
    if(boot<0 || budget<0 || strncmp(argv[1],"pt1-",4) || strlen(argv[1])!=40 ||
       strchr(argv[1],'/') || strcmp(argv[1]+36,".gba") ||
       !exists("run.lua") || exists("inputs.csv") || exists("result.txt")) {
        fprintf(stderr,"invalid or already used prepared run\n");return 2;
    }
    struct stat sb;
    if(flash && (lstat("fixture.sav",&sb) || !S_ISREG(sb.st_mode) ||
                 sb.st_nlink!=1 || sb.st_size!=131072)) {
        fprintf(stderr,"invalid isolated flash fixture\n");return 2;
    }
    signal(SIGINT,interrupt);signal(SIGTERM,interrupt);
    int rc=3, initialized=0, configured=0, attached=0, scripting=0, engine_initialized=0;
    struct mCore *core=mCoreCreate(mPLATFORM_GBA);
    struct mScriptContext ctx;
    struct Runner r={&ctx,0};
    static color_t pixels[240*160];
    if(!core || !core->init(core)) goto done;
    initialized=1;
    mCoreInitConfig(core,"custodian-pt1");
    configured=1;
    core->setVideoBuffer(core,pixels,240);
    if(!mCoreLoadFile(core,argv[1])) { fprintf(stderr,"ROM load failed\n");goto done; }
    /* Explicit cartridge hardware configuration; no gameplay memory writes.
     * Only the fixed run-local file is accepted. Default path unchanged. */
    if(flash && !mCoreLoadSaveFile(core,"fixture.sav",false)) {
        fprintf(stderr,"flash backing load failed\n");goto done;
    }
    core->reset(core);
    if(flash) {
        struct GBA *gba=core->board;
        GBASavedataForceType(&gba->memory.savedata,SAVEDATA_FLASH1M);
        if(gba->memory.savedata.type!=SAVEDATA_FLASH1M ||
           !gba->memory.savedata.data || !gba->memory.savedata.vf ||
           GBASavedataSize(&gba->memory.savedata)!=131072) {
            fprintf(stderr,"flash geometry initialization failed\n");goto done;
        }
        fprintf(stderr,"PT1_FLASH1M ready\n");fflush(stderr);
    }
    progress("boot",0);
    for(int i=0;i<boot && !stopped;i++) {
        core->runFrame(core);
        if((i+1)%30==0 || i+1==boot) progress("boot",i+1);
    }
    if(stopped) {rc=6;goto done;}
    if(mSCRIPT_ENGINE_LUA->init) mSCRIPT_ENGINE_LUA->init(mSCRIPT_ENGINE_LUA);
    engine_initialized=1;
    mScriptContextInit(&ctx); scripting=1;
    struct mScriptEngineContext *lua=mScriptContextRegisterEngine(&ctx,mSCRIPT_ENGINE_LUA);
    if(!lua) {fprintf(stderr,"Lua engine unavailable\n");goto done;}
    mScriptContextAttachStdlib(&ctx);
    mScriptContextAttachLogger(&ctx,NULL);
    mScriptContextAttachCore(&ctx,core);attached=1;
    struct mCoreCallbacks cb={0};
    cb.context=&r;cb.videoFrameEnded=frame_end;cb.keysRead=keys_read;cb.coreCrashed=crash;
    core->addCoreCallbacks(core,&cb);
    if(!mScriptContextLoadFile(&ctx,"run.lua") || !lua->run(lua)) {
        fprintf(stderr,"Lua load/run failed: %s\n",lua->getError(lua)?lua->getError(lua):"unknown");goto done;
    }
    if(!exists("inputs.csv")) {fprintf(stderr,"Lua refused replay\n");goto done;}
    int replayed=0;
    progress("replay",0);
    while(replayed<budget && !stopped && !r.crashed && !exists("result.txt")) {
        core->runFrame(core);
        ++replayed;
        if(replayed%30==0) progress("replay",replayed);
    }
    if(replayed%30) progress("replay",replayed);
    if(stopped) {
        fprintf(stderr,"interrupted\n");rc=6;goto done;
    }
    if(r.crashed) {
        fprintf(stderr,"core crashed\n");rc=4;goto done;
    }
    if(!exists("result.txt")) {
        fprintf(stderr,"exhausted frame budget\n");rc=5;goto done;
    }
    FILE *f=fopen("result.txt","r");
    char line[64]={0};
    if(f) {fgets(line,sizeof line,f);fclose(f);}
    rc=(!r.crashed && !strcmp(line,"REPLAY_COMPLETE\n"))?0:4;
done:
    if(initialized) {
        core->setKeys(core,0);
        if(attached) {
            mScriptContextTriggerCallback(&ctx,"stop");
            core->clearCoreCallbacks(core);
            mScriptContextDetachCore(&ctx);
        }
    }
    if(scripting) mScriptContextDeinit(&ctx);
    if(engine_initialized && mSCRIPT_ENGINE_LUA->deinit) mSCRIPT_ENGINE_LUA->deinit(mSCRIPT_ENGINE_LUA);
    if(configured) mCoreConfigDeinit(&core->config);
    if(initialized) core->deinit(core);
    if(initialized) {
        protocol_record("PT1_CLEANUP complete\n");
    }
    close(protocol_fd);
    fprintf(stderr,"PT1 headless exit %d\n",rc);
    return rc;
}

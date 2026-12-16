"""Rebuild the committed component after editing index.html or assets. No npm build."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'cloud_frontend'


def build():
    DEST.mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'assets', DEST / 'assets', dirs_exist_ok=True)
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    html = html.replace('/assets/', './assets/')
    html = html.replace('The Python lab is not connected. Start START_WINDOWS.bat or run python launch.py, keep its terminal open, and use the address it opens.', 'The hosted Python session is not responding. Reload the game and check the Streamlit logs if the issue persists.')
    bridge = (ROOT / 'cloud_bridge.js').read_text(encoding='utf-8')
    html = html.replace('<head>', '<head>\n<script>\n' + bridge + '\n</script>', 1)
    html = html.replace('<body>', '<body>\n<div id="cloudViewport">', 1)
    html = html.replace('<canvas id="confetti"', '</div>\n<canvas id="confetti"', 1)
    cloud_css = '''<style>html,body{height:100%;margin:0;overflow:hidden}
#cloudViewport{height:100vh;overflow:auto;overscroll-behavior:contain}
.quest-modal-open #cloudViewport,.tutorial-open #cloudViewport,.album-open #cloudViewport{overflow:hidden}
</style>'''
    html = html.replace('</head>', cloud_css + '\n</head>', 1)
    # Submit the 60 study points together, avoiding 60 separate Streamlit reruns.
    batch_study = r'''<script>
$('sweepRun').onclick=async()=>{
 const button=$('sweepRun');button.disabled=true;button.textContent='Calculating…';sweepRows=[];
 const key=$('sweep').value,spec=specs.find(s=>s[0]===key),base=inputs();
 const samples=Array.from({length:60},(_,i)=>({...base,[key]:spec[3]+(spec[4]-spec[3])*i/59}));
 try{
  const rows=await window.powerGardenSolveMany(samples);
  rows.forEach((row,i)=>{if(!row.ok)return;const r=row.data.result;sweepRows.push({parameter:key,value:samples[i][key],net_kw:r.net_kw,efficiency:r.efficiency,t3_K:r.states[2].T_K,within_limit:r.states[2].T_K<=1400})});
  $('sweepNote').textContent=sweepRows.length+' valid solutions. '+sweepRows.filter(v=>!v.within_limit).length+' exceed 1400 K; flags are included in CSV.';
  chart('sweepPower','Net power',[{name:'Net shaft output',data:sweepRows.map(r=>[r.value,r.net_kw])}],spec[1],'kW');
  chart('sweepEfficiency','Net work / heat input',[{name:'Operating ratio',data:sweepRows.filter(r=>r.efficiency!=null).map(r=>[r.value,100*r.efficiency])}],spec[1],'%');
 }catch(e){$('sweepNote').textContent='Study could not finish: '+e.message}
 finally{button.disabled=false;button.textContent='Run study'}
};
</script>'''
    html = html.replace('</body>', batch_study + '\n</body>', 1)
    (DEST / 'index.html').write_text(html, encoding='utf-8')
    return DEST / 'index.html'


if __name__ == '__main__':
    print('Prepared ' + str(build()))

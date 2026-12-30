const BASE='https://cicrsxtlabedckxiebvk.supabase.co',KEY='sb_publishable_8H7Q2T4K1lyP1lBTGquIIQ_6tbJZi3b';
let auth=null;
async function request(path,method='GET',body,token,prefer){
 const headers={apikey:KEY,'Content-Type':'application/json'};
 if(token)headers.Authorization='Bearer '+token;
 if(prefer)headers.Prefer=prefer;
 const r=await fetch(BASE+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),cache:'no-store',signal:AbortSignal.timeout(20000)});
 const raw=await r.text();let data;try{data=JSON.parse(raw)}catch{data=null}
 if(!r.ok)throw Error(data?.msg||data?.message||data?.error_description||'Cloud request failed ('+r.status+')');
 return data;
}
async function accessToken(){
 if(!auth)throw Error('Sign in first.');
 if(auth.expires_at && auth.expires_at>Date.now()/1000+60)return auth.access_token;
 if(!auth.expires_at && !auth.refresh_token)return auth.access_token;
 try{const next=await request('/auth/v1/token?grant_type=refresh_token','POST',{refresh_token:auth.refresh_token});if(!next?.access_token||next.user?.id!==auth.user.id)throw Error('Invalid refreshed session');auth=next;return auth.access_token}catch(e){auth=null;throw Error('Session expired or cloud unavailable. Sign in again. Local data unchanged.')}
}
export function bindCloud(getSession,restoreSession){
 const $=id=>document.getElementById(id),status=s=>$('cloudStatus').textContent=s;
 let busy=false;
 function render(){ if(!auth)$('cloudItems').replaceChildren();$('cloudForm').hidden=!!auth;$('cloudActions').hidden=!auth;$('cloudAccount').textContent=auth?.user?.email||'';for(const id of ['cloudBackup','cloudList','cloudLogout','cloudSignup'])$(id).disabled=busy; }
 async function run(fn){if(busy)return;busy=true;render();try{await fn()}catch(e){status(e.message||'Cloud unavailable. Local data unchanged.')}finally{busy=false;render()}}
 async function login(signup){if(!$('cloudForm').reportValidity())return;const email=$('cloudEmail').value.trim(),password=$('cloudPassword').value;$('cloudPassword').value='';await run(async()=>{const data=await request(signup?'/auth/v1/signup':'/auth/v1/token?grant_type=password','POST',{email,password});if(data?.access_token&&data?.user?.id){auth=data;status('Signed in. Backups are manual.')}else if(signup)status('Check your email to confirm your account, then sign in.');else throw Error('No authenticated session returned.')})}
 $('cloudForm').onsubmit=e=>{e.preventDefault();void login(false)};
 $('cloudSignup').onclick=()=>login(true);
 $('cloudLogout').onclick=()=>run(async()=>{const token=auth?.access_token;auth=null;$('cloudItems').replaceChildren();status('Signed out on this device.');if(token){try{await request('/auth/v1/logout?scope=local','POST',undefined,token)}catch{status('Signed out locally. Server logout could not be confirmed.')}}});
 $('cloudBackup').onclick=()=>run(async()=>{if(!auth)return;const s=getSession();if(!s.text.trim())throw Error('Create a transcript first.');if(!confirm('Send this transcript and its timestamps to your private cloud account? Audio stays local.'))return;await request('/rest/v1/echo_sessions?on_conflict=id','POST',{id:s.id,user_id:auth.user.id,title:s.title,transcript:s.text,language:s.language,duration_seconds:s.sourceDuration||0,segments:s.segments,updated_at:s.updated},await accessToken(),'resolution=merge-duplicates,return=minimal');status('Transcript backed up. Audio remains local.')});
 $('cloudList').onclick=()=>run(async()=>{if(!auth)return;const rows=await request('/rest/v1/echo_sessions?select=id,title,transcript,updated_at,language,duration_seconds,segments,user_id&user_id=eq.'+encodeURIComponent(auth.user.id)+'&order=updated_at.desc&limit=100','GET',undefined,await accessToken());$('cloudItems').replaceChildren();if(!Array.isArray(rows)||rows.some(x=>x.user_id!==auth.user.id))throw Error('Cloud account isolation check failed. No backups displayed.');for(const x of rows){const d=document.createElement('details'),s=document.createElement('summary'),p=document.createElement('p');s.textContent=x.title;p.textContent=x.transcript;const b=document.createElement('button');b.textContent='Restore local copy';b.onclick=()=>run(async()=>{if(!auth)throw Error('Sign in first.');await restoreSession(x);status('Restored a new local copy. Existing sessions unchanged.')});d.append(s,p,b);$('cloudItems').append(d)}status(rows.length+' cloud backups listed. Local sessions unchanged.')});
 render();
}

export const ALLOWED={'Pending review':['Accepted','Declined'],Accepted:['Completed'],Declined:[],Completed:[]};
export function validate(input){
 const rider=String(input.rider||'').trim(),bike=input.bike,problem=String(input.problem||'').trim(),day=String(input.day||'').trim();
 if(!rider||rider.length>80)throw Error('Enter a fictional rider label (1–80 characters).');
 if(!['city','road','other'].includes(bike))throw Error('Choose city, road or other.');
 if(!problem||problem.length>240)throw Error('Describe the problem in 1–240 characters.');
 if(day.length>40)throw Error('Use at most 40 characters for the preferred day.');
 return {rider,bike,problem,day};
}
export function change(record,next){if(!ALLOWED[record.status]?.includes(next))throw Error(`Cannot change ${record.status} to ${next}.`);return {...record,status:next};}
export function handoff(status){return {'Pending review':'The shop needs to review your request. No repair time is confirmed.',Accepted:'The shop accepted the job. Contact the shop to arrange a time; the requested day is not a booking.',Declined:'The shop cannot accept this job. Contact the shop about alternatives.',Completed:'The repair is complete. Contact the shop to confirm pickup arrangements.'}[status];}
export function load(storage){const raw=storage.getItem('bench-bolt-demo-v1');if(!raw)return [];const rows=JSON.parse(raw);if(!Array.isArray(rows)||rows.some(r=>!r.id||!Object.hasOwn(ALLOWED,r.status)))throw Error('Saved demo data could not be read. Use another browser profile or clear this site’s data.');return rows.map(r=>({...validate(r),id:r.id,status:r.status}));}
export function persist(storage,records){storage.setItem('bench-bolt-demo-v1',JSON.stringify(records));}

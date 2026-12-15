PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vidyavardhaka College | Parent announcements</title>
<style>
body{font:16px/1.6 system-ui,sans-serif;background:#f4f6fa;color:#17243a;margin:0;padding:40px 20px}
main{max-width:760px;margin:auto;background:white;padding:32px;border-radius:14px;border:1px solid #dce3ed}
h1{font-size:27px;line-height:1.25}h2{font-size:19px;margin-top:28px}label{display:block;margin-top:20px;font-weight:600}
input{display:block;padding:12px;margin-top:6px;max-width:100%;box-sizing:border-box}input[type=password]{width:100%;border:1px solid #aebbcf;border-radius:5px}
button{padding:12px 18px;background:#173d72;color:white;border:0;border-radius:5px;cursor:pointer;margin:14px 10px 0 0;font-size:15px}
button:disabled{opacity:.5}#status{white-space:pre-wrap;padding:16px;background:#eef3fa;border-radius:6px;min-height:24px}
small{color:#4c5c72}ol{padding-left:22px}
</style></head><body><main>
<h1>Vidyavardhaka College of Engineering, Mysuru</h1><p>Faculty uploads for parent announcements</p>
<p>Upload a CSV with 10–15 student records. Calls read the selected message from each student's record. Parents use their phone keypad; they do not need to speak.</p>
<label for="key">Faculty access key</label><input id="key" type="password" autocomplete="off" placeholder="Enter your locally configured access key">
<h2>1. Fill the template</h2><p>The template has two example records. Replace the names, phone numbers, marks, attendance, SAP schedule and mentor details with your records. Add rows as needed, up to 15. Enter all details in English; Hindi and Kannada spellings are added to the saved CSV automatically.</p>
<button id="download" type="button">Download CSV template</button>
<h2>2. Upload the completed CSV</h2><label for="csv">Student CSV file</label><input id="csv" type="file" accept=".csv,text/csv">
<small>Save as CSV UTF-8. Attendance: 0–100. Template SAP date: DD/MM/YYYY. Marks: out of 100. Up to 15 rows per upload.</small><br>
<label for="date-format">SAP date format in your CSV</label><select id="date-format"><option value="day_first">DD/MM/YYYY (day first)</option><option value="iso">YYYY-MM-DD</option><option value="month_first">MM/DD/YYYY (month first)</option></select><br><button id="upload" type="button">Validate and save CSV</button>
<p id="status" role="status" aria-live="polite">No file uploaded. Saving a CSV does not place any calls.</p>
<h2>Call sequence</h2><ol>
<li>English: 1. Kannada: 2. Hindi: 3.</li>
<li>Parent of the named student: 1 to confirm, 2 for wrong number.</li>
<li>All marks: 1. Attendance: 2. Upcoming SAP date: 3.</li>
<li>Replay the message: 1. Exit: 2. Return to the main menu: 3. The closing message gives the mentor's name and phone number.</li>
</ol></main><script>
const status=document.getElementById('status');
function headers(){const key=document.getElementById('key').value.trim();if(!key)throw Error('Enter your faculty access key.');return {'X-Admin-Token':key};}
async function checked(response){if(!response.ok){let text;try{const body=await response.json();text=typeof body.detail==='string'?body.detail:JSON.stringify(body.detail);}catch{text='Request failed.';}throw Error(text);}return response;}
document.getElementById('download').onclick=async()=>{try{const response=await checked(await fetch('/faculty/template',{headers:headers()}));const url=URL.createObjectURL(await response.blob());const link=document.createElement('a');link.href=url;link.download='faculty_students_template.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(error){status.textContent=error.message;}};
document.getElementById('upload').onclick=async()=>{const button=document.getElementById('upload');try{const file=document.getElementById('csv').files[0];if(!file)throw Error('Choose a CSV file.');const auth=headers();const form=new FormData();form.append('file',file);form.append('date_format',document.getElementById('date-format').value);button.disabled=true;status.textContent='Validating and saving CSV…';const response=await checked(await fetch('/faculty/upload',{method:'POST',headers:auth,body:form}));const result=await response.json();status.textContent=`Saved ${result.students} student records. No calls placed.`;if(result.warnings.length){status.textContent+='\\nMissing details will be announced as unavailable:\\n'+result.warnings.map(row=>row.student_id+': '+row.missing.join(', ')).join('\\n');}}catch(error){status.textContent=error.message;}finally{button.disabled=false;}};
</script></body></html>'''

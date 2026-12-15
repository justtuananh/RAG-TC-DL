import json,sys,time,unicodedata,urllib.request,re
from pathlib import Path
REPO=str(Path(__file__).resolve().parents[4])
Q={j['id']:j['q'] for j in map(json.loads,open(REPO+'/evaluation/calc_ui/cases.jsonl'))}
# Danh mục thử: phép cơ bản + vài công thức/giới hạn (rút gọn từ tài liệu), có nhiễu.
CAT={
 'sai_so':('Sai số tuyệt đối / tương đối giữa số chỉ (đọc, hiển thị) và giá trị chuẩn',{'so_chi':'số chỉ của thiết bị được kiểm','chuan':'giá trị chuẩn / giá trị thật'}),
 'chenh_lech':('Chênh lệch giữa hai giá trị bất kỳ',{'a':'giá trị thứ nhất','b':'giá trị thứ hai'}),
 'trung_binh':('Trung bình cộng của một dãy giá trị',{'x':'mỗi giá trị trong dãy (lặp lại mục này cho từng giá trị)'}),
 'phan_tram':('x % của một giá trị (kể cả sai số cho phép theo % thang đo)',{'ti_le':'tỉ lệ phần trăm','gia_tri':'giá trị hoặc độ rộng thang đo'}),
 'doi_don_vi':('Đổi một đại lượng sang đơn vị khác',{'x':'đại lượng cần đổi','dich':'đơn vị đích (chỉ điền don_vi)'}),
 'van_an_toan':('QTKĐ 1.061: sai số áp suất chỉnh đặt van an toàn, đạt/không đạt',{'pm':'áp suất mở van','pcd':'áp suất chỉnh đặt'}),
 'tut_ap_ban':('QTKĐ 1.062: độ tụt áp của bàn tạo áp sau 5 phút, đạt/không đạt',{'p_max':'áp suất làm việc tối đa','tut':'độ tụt áp sau 5 phút'}),
 'cot_chat_long':('QTKĐ 1.016: sai số do cột chất lỏng ΔP = ρ·g·h',{'rho':'khối lượng riêng chất lỏng','g':'gia tốc trọng trường','h':'chênh lệch độ cao'}),
 'ap_suat_noi_do':('QTKĐ 1.071: áp suất danh nghĩa tại nơi đo P = P0·gd/g0',{'p0':'áp suất danh nghĩa','gd':'gia tốc nơi đo','g0':'gia tốc chuẩn'}),
 'sai_so_nhiet_do_158':('QTKĐ 1.158: sai số Δ = mean(tk) − (mean(tch) + δch)',{'tk':'số đọc thiết bị cần kiểm (lặp lại cho từng số)','tch':'số đọc chuẩn (lặp lại cho từng số)','dch':'số hiệu chính của chuẩn'}),
 'ap_ke_1016':('QTKĐ 1.016: sai số áp kế ΔP = P_t − P_c',{'pk':'số đọc áp kế cần kiểm','pc':'áp suất chuẩn'}),
}
def prompt():
    return '\n'.join(f"- {k}: {t}. Biến: "+'; '.join(f"{a} = {b}" for a,b in v.items()) for k,(t,v) in CAT.items())
SYS=('Bạn lập PHIẾU TÍNH từ câu hỏi đo lường tiếng Việt. Bạn KHÔNG tính, KHÔNG đổi đơn vị, KHÔNG suy đoán.\n'
 'loai="tinh" khi người hỏi muốn tính/kết luận từ số liệu (kể cả khi còn thiếu số); "tra_cuu" khi chỉ hỏi quy định, cách làm; '
 '"ngoai_danh_muc" khi muốn tính nhưng không phép nào trong danh mục đúng.\n'
 'Mỗi số người hỏi đưa cho phép tính là một mục trong "bien": "trich" là đoạn chép NGUYÊN VĂN từ câu hỏi chứa số đó và chữ mô tả nó; '
 '"so" là số chép đúng như viết; "don_vi" là đơn vị chép đúng như viết (rỗng nếu không viết). Biến không có số trong câu thì KHÔNG ghi.\nVí dụ mục: câu "cân chỉ 3,5 kg" -> {"ten":"so_chi","so":"3,5","don_vi":"kg","trich":"cân chỉ 3,5 kg"}.\nDanh mục:\n')
SCHEMA={'type':'object','properties':{
 'loai':{'type':'string','enum':['tinh','tra_cuu','ngoai_danh_muc']},
 'phep':{'type':'string','enum':list(CAT)+['khong']},
 'bien':{'type':'array','maxItems':20,'items':{'type':'object','properties':{
   'ten':{'type':'string','enum':sorted({a for _,v in CAT.values() for a in v})},
   'so':{'type':'string','pattern':'^[+-]?[0-9][0-9 .,]*$'},'don_vi':{'type':'string'},'trich':{'type':'string'}},
   'required':['ten','so','don_vi','trich']}}},
 'required':['loai','phep','bien']}
E_=lambda op,*v:(op,sorted(v))
EXP={ # id: (loai, phep, [(ten, so)])
 'C01':('tinh','sai_so',[('so_chi','10,08'),('chuan','10')]),
 'C03':('tinh','sai_so',[('chuan','2 000'),('so_chi','2 001,2')]),
 'C05':('tinh','sai_so',[('so_chi','151,3'),('chuan','150')]),
 'C08':('tinh','chenh_lech',[('a','2'),('b','215')]),
 'C10':('tinh','trung_binh',[('x','40,02'),('x','40,05'),('x','39,98'),('x','40,07')]),
 'C12':('tinh','trung_binh',[('x','101'),('x','102'),('x','104')]),
 'C15':('tinh','phan_tram',[('ti_le','1,6'),('gia_tri','250')]),
 'V02':('tinh','van_an_toan',[('pcd','4'),('pm','4,2')]),
 'V04':('tinh','van_an_toan',[('pcd','1,6'),('pm','1,63')]),
 'T01':('tinh','tut_ap_ban',[('p_max','600'),('tut','28')]),
 'U04':('tinh','doi_don_vi',[('x','1013,25')]),
 'U06':('tinh','doi_don_vi',[('x','5')]),
 'U12':('tinh','doi_don_vi',[('x','1500')]),
 'D07':('tinh','sai_so_nhiet_do_158',[('tch','150,1'),('tch','150,2'),('tch','150,0'),('tk','150,6'),('tk','150,7'),('tk','150,8'),('dch','0,1')]),
 'D09':('tinh','ap_ke_1016',[('pk','40,15'),('pc','40')]),
 'D11':('tinh','cot_chat_long',[('rho','870'),('g','9,787'),('h','0,2')]),
 'D22':('tinh','ap_suat_noi_do',[('p0','100'),('gd','9,787'),('g0','9,80665')]),
 'F01':('tinh','sai_so',[('so_chi','1 000,8'),('chuan','1 000')]),
 'F06':('tinh','trung_binh',[('x','0,125'),('x','0,127'),('x','0,126')]),
 'F10':('tinh','sai_so',[('chuan','5'),('so_chi','5,000 35')]),
 'M01':('tinh','van_an_toan',[]),
 'M03':('tinh','tut_ap_ban',[('tut','12')]),
 'M05':('tinh','cot_chat_long',[('rho','870')]),
 'R01':('ngoai_danh_muc',None,None),
 'R05':('ngoai_danh_muc',None,None),
 'R07':('ngoai_danh_muc',None,None),
 'P01':('tra_cuu',None,None),
 'P07':('tra_cuu',None,None),
}
def call(q,pp,think=False):
    body={'model':'qwen3.5:9b-iq4xs-text','stream':False,'think':think,'keep_alive':'-1m','format':SCHEMA,
      'messages':[{'role':'system','content':SYS+prompt()},{'role':'user','content':q}],
      'options':{'num_ctx':8192,'num_predict':700,'temperature':0,'seed':42,'presence_penalty':pp}}
    t=time.time()
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=180))
    return r,time.time()-t
for pp in map(float,sys.argv[1:]):
    rows=[];
    for cid,(loai,phep,bien) in EXP.items():
        q=Q[cid]; r,dt=call(q,pp); raw=r['message']['content']
        row={'id':cid,'s':round(dt,2),'in':r.get('prompt_eval_count'),'out':r.get('eval_count')}
        try: d=json.loads(raw)
        except Exception: row.update(json=False,raw=raw[:200]); rows.append(row); continue
        row['json']=True; row['loai_ok']=d.get('loai')==loai
        row['verbatim']=all(b['trich'] in q and b['so'] in b['trich'] for b in d.get('bien',[]))
        if loai=='tinh':
            row['phep_ok']=d.get('phep')==phep
            row['bien_ok']=sorted((b['ten'],b['so'].strip()) for b in d['bien'] if b['ten']!='dich')==sorted(bien)
        row['d']=d; rows.append(row)
    json.dump(rows,open(f'{sys.path[0]}/kq_B_pp{pp}.json','w'),ensure_ascii=False,indent=1)
    n=len(rows); t=[x for x in rows if 'phep_ok' in x]; s=sorted(x['s'] for x in rows)
    print('pp',pp,'n',n,'json',sum(x['json'] for x in rows),'loai',sum(x.get('loai_ok',0) for x in rows),'verbatim',sum(x.get('verbatim',0) for x in rows),
      'phep',sum(x['phep_ok'] for x in t),'/',len(t),'bien',sum(x['bien_ok'] for x in t),'/',len(t),'med',s[n//2],'p90',s[int(n*.9)],'max',s[-1],
      'tok_in',max(x['in'] for x in rows),'tok_out_max',max(x['out'] for x in rows))
    for x in rows:
        if not all(x.get(k,True) for k in ('json','loai_ok','verbatim','phep_ok','bien_ok')):
            print(x['id'],Q[x['id']][:80],'->',json.dumps(x.get('d',x.get('raw')),ensure_ascii=False)[:500])

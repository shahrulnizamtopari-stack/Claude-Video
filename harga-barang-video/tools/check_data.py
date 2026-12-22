# Run in a folder holding pricecatcher_2022-01.parquet and _2026-11.parquet saved as pc_<month>.parquet,
# lookup_item.csv (storage.data.gov.my/pricecatcher) and cpi_2d.csv (storage.dosm.gov.my/cpi). Needs duckdb.
import duckdb
items={'AYAM BERSIH - STANDARD':'1kg','TELUR AYAM GRED A':'30 biji','BERAS SUPER CAP RAMBUTAN 5% (IMPORT)':'10kg','MINYAK MASAK PAKET (PELBAGAI JENAMA)':'1kg','GULA PUTIH BERTAPIS KASAR (PELBAGAI JENAMA)':'1kg','TEPUNG GANDUM NGP (BERBUNGKUS, CAP SAUH)':'1kg','SARDIN CAP AYAM (SOS TOMATO)':'425 g','SANTAN KELAPA JENAMA KARA':'200 ml','SERBUK KARI AYAM DAN DAGING ADABI':'250g','MAGGI MI SEGERA PERISA KARI':'5 X 79g','BAWANG BESAR KUNING/HOLLAND':'1kg','NESCAFE CLASSIC (PAKET)':'200 g'}
A=B=MA=MB=0
for n,u in items.items():
    r=duckdb.execute("""with c as (select item_code from 'lookup_item.csv' where item=? and unit=?), a as (select premise_code,median(price) m from 'pc_2022-01.parquet' where item_code in (from c) group by 1), b as (select premise_code,median(price) m from 'pc_2026-11.parquet' where item_code in (from c) group by 1)
    select count(*),median(a.m),median(b.m),avg(a.m),avg(b.m) from a join b using(premise_code)""",[n,u]).fetchone()
    print(n,u,r[0],[round(x,2) for x in r[1:]]); A+=round(r[1],2);B+=round(r[2],2);MA+=r[3];MB+=r[4]
print('median sum',round(A,2),round(B,2),round(100*(B/A-1),1),'mean sum',round(MA,2),round(MB,2),round(100*(MB/MA-1),1))
for d in ('overall','01'):
    v=dict((str(a),b) for a,b in duckdb.execute("select date,index from 'cpi_2d.csv' where division=? and date in ('2011-11-01','2022-01-01','2025-11-01','2026-11-01')",[d]).fetchall()); print(d,v,'15y %',round(100*(v['2026-11-01']/v['2011-11-01']-1),1),'RM100 now =',round(100*v['2011-11-01']/v['2026-11-01'],1),'since Jan22 %',round(100*(v['2026-11-01']/v['2022-01-01']-1),1))

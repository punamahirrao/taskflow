const fs = require('fs');
const path = require('path');
const packages = process.argv[2];
const {instance} = require(path.join(packages,'@viz-js/viz/dist/viz.cjs'));
const sharp = require(path.join(packages,'sharp'));
(async()=>{
  const viz=await instance();
  for(const name of [...Array(10).keys()].map(n=>`panel-${n}`).concat(['overview'])) {
    const dot=fs.readFileSync(`tmp/pdfs/${name}.dot`,'utf8');
    const rendered=viz.render(dot,{format:'svg',engine:'dot'});
    if(rendered.errors.some(e=>e.level==='error')) throw new Error(JSON.stringify(rendered.errors));
    const svg=rendered.output;
    fs.writeFileSync(`tmp/pdfs/${name}.svg`,svg);
    const result=await sharp(Buffer.from(svg),{density:144,limitInputPixels:false}).png().toFile(`tmp/pdfs/${name}.png`);
    console.log(name,result.width,result.height);
  }
})();

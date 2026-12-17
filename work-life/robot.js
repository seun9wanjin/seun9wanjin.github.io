// Public profile sprite. Coordinates are relative to the contact point between the feet.
(() => {
  const colors = {
    n:'#18263a', d:'#283a55', o:'#465d7d', s:'#708cb1', m:'#92adcf',
    l:'#c0d8f0', i:'#deedfb', w:'#f4fbff', b:'#adfff5', c:'#49e7d8',
    t:'#16b6af', f:'#157e85', u:'#1d535d', q:'#8473ce', v:'#b7a1fa',
    p:'#efc8ff', r:'#f78170', x:'#fc9b62', a:'#ffca64', y:'#ffe99d',
    g:'#69e387', e:'#2bb26e', h:'#c1fc8d', z:'#18855c'
  };

  // Batch the horizontal runs of each ink into a single SVG path.
  function pixels(x, y, art) {
    const paths = {};
    art.trim().split('\n').forEach((line, row) => {
      for (const run of line.trim().matchAll(/([a-z])\1*/g)) {
        const ink = run[1];
        paths[ink] = (paths[ink] || '') + `M${x + run.index} ${y + row}h${run[0].length}v1H${x + run.index}Z`;
      }
    });
    return Object.entries(paths).map(([ink, d]) => `<path fill="${colors[ink]}" d="${d}"/>`).join('');
  }

  const head = pixels(-13, 7, `
    .....sssssssssssssssss
    ...sllwwwwwwwwwwwwwwwwls
    ..sliiiiiiiiiiiiiiiiiiils
    ..miiilllllllllllllllllim
    .slliisooooooooooooooooilm
    .sllimdddddddddddddddddsim
    .sllionnnnnnnnnnnnnnnnnoim
    .sllionnnnnnnnnnnnnnnnnoim
    .sllionnnnnnnnnnnnnnnnnoim
    .sllionnnnnnnnnnnnnnnnnoim
    .sllimonnnnnnnnnnnnnnnnoim
    ..sllimooooooooooooooomil
    ..oslliillllllllllllliils
    ...osmmllllllllllllllmmo
    .....oosssssssssssssso`) +
    pixels(-15, 12, `
    ..ffff
    .ftcctf
    .ftcccf
    .fctctf
    .fttttf
    .uffffu
    ..uuuu`) +
    pixels(12, 12, `
    .ftf
    .ftcf
    .ftcf
    .fttf
    .fuf`);
  const eye = `uwbu
               ubbu
               ubbu
               uccu
               uccu`;
  const face = `<g class="wlb-blink">${pixels(-5, 13, eye)}${pixels(4, 13, eye)}</g>` +
    pixels(-6, 17, `rr....b..b...rr
                   .......cc`);
  const vest = pixels(-9, 20, `
    ..ddddddddddd
    .dfccffollllso
    dtcfosliiiiiilo
    dtfdolllwwwwiiso
    dtfdollllddddilo
    dffdomllldccdlmo
    dffdooilldttdlmo
    .dodomlllddddmso
    ..dddosmmmmmssd
    ....dddooooodd`);
  const collar = pixels(-7, 20, `
    .yyyyyyyyyaaa
    .aaayyyyyaaaax
    ..xxaaaaaaxxx
    ...rrrrrrr`);
  const scarf = [
    pixels(-10, 22, `...axx
                     ..aax
                     ..aax
                     .aax
                     .xx`),
    pixels(-13, 21, `....aaxxxx
                     ...yyaaxx
                     ..yaaxxr
                     .aaxx
                     ..rr`),
    pixels(-16, 19, `...aaaxxx
                     .yyaaayyaaaxx
                     .aaaxxxaaxxxr
                     ...xr..rrr
                     ..rx`)
  ];

  function torso(pace) {
    const far = pace === 2 ? pixels(5, 19, `
      ......dwwd
      .....dwiil
      .dd..cllms
      dlsdddtss
      dmlosood
      .dooodd`) : pixels(5, 22, `
      dd
      dssd
      .dmod
      ..dod
      ..cftd
      ..ilms
      ..lmmd
      ...dd`);
    const near = pixels(pace === 2 ? -11 : -9, pace === 2 ? 22 : 23, `
      .....dood
      ....dliio
      ...dilmso
      ..dmsosd
      .dcttfd
      diwilmd
      dillmsd
      .dmssd`);
    const sprout = pixels(-7, 0, `.hhhg
                        .gghhgg
                        ..egggg
                        ...zeeeg`) +
      (pace ? pixels(0, -1, `....ghhh
                            ..ghhhgg
                            .gggggez
                            .gggee
                            .ezz`) : pixels(0, 2, 'g')) +
      (pace === 2 ? pixels(-1, -2, `.ya
                                    yaax
                                    .ax`) : '');
    return `<g class="wlb-body">
      <g class="wlb-far">${far}</g>
      ${vest}<g class="wlb-scarf">${scarf[pace]}</g>${collar}
      <g class="wlb-near">${near}</g>
      ${head}${face}
      ${pixels(-2, 3, '.eg\n.eg\n.eg\nffff')}
      <g class="wlb-sprout">${sprout}</g>
    </g>`;
  }

  // One gait cycle. The second leg is half a cycle behind the first.
  // Each row describes the ankle offset, toe clearance, knee offset and knee height.
  const walk = [[5,0,3,31],[3,0,2,31],[0,0,1,31],[-3,0,0,31],
                [-5,0,-1,31],[-4,2,0,30],[0,3,2,29],[3,2,3,30]];
  const run  = [[8,1,4,30],[4,0,3,31],[0,0,2,31],[-4,1,-1,30],
                [-8,3,-3,29],[-6,5,0,29],[0,5,3,28],[4,4,5,28]];

  function stride([dx, lift, bend, knee], far) {
    const hip = far ? -1 : 1, ankle = hip + dx, bottom = 36 - lift;
    const joint = hip + bend, heel = bottom - 3;
    const leg = `M${hip} 27L${joint} ${knee}L${ankle} ${heel}`;
    const shoe = lift >= 3 && dx < 0
      ? `.tcc...
         .clis..
         .fillso
         ..tissd
         ...ftf.`
      : lift && dx > 2
      ? `....ff.
         ...tiic
         .dclllc
         .llmsf.
         .ttttf.`
      : `.dfffd.
         .dliiil
         .dlllls
         .fttttf`;
    return `<g fill="none" stroke-linecap="square" stroke-linejoin="round">
      <path d="${leg}" stroke="#283a55" stroke-width="4"/>
      <path d="${leg}" stroke="${far ? '#465d7d' : '#708cb1'}" stroke-width="2"/>
    </g>${pixels(ankle - 3, bottom - shoe.split('\n').length, shoe)}`;
  }

  function legs(pace) {
    if (!pace) {
      const boot = `.dosd.
                    .dmsd.
                    .dood.
                    dflifd
                    dillms
                    fttttf`;
      return pixels(-6, 29, '.dood...dood') + pixels(-6, 30, boot) + pixels(1, 30, boot);
    }
    const frames = pace === 1 ? walk : run;
    return frames.map((step, i) => `<g class="wlb-frame" style="--offset:${i / 8 - 1}">
      ${stride(frames[(i + 4) % 8], true)}${stride(step, false)}
    </g>`).join('');
  }

  function charms(pace) {
    const star = pixels(0, 0, `...y
                              ...y
                              ..aya
                              yywwwyy
                              ..aya
                              ...a
                              ...a`);
    const ring = pixels(0, 0, `..vv
                               .vppv
                               vp..pv
                               vq..qv
                               .qvvq
                               ..qq`);
    const diamond = pixels(0, 0, `..x
                                  .xyx
                                  xyyyx
                                  .rxr
                                  ..r`);
    let output = `<g transform="translate(16 6) scale(.78)"><g class="wlb-star">${star}</g></g>`;
    if (pace) {
      output += `<g transform="translate(-21 5) scale(.87)"><g class="wlb-ring">${ring}</g></g>
        <g class="wlb-dash">${pixels(-18, 29, 'fff\n....\nuuuu')}</g>`;
    }
    if (pace === 2) {
      output += `<g transform="translate(17 25) scale(.75)"><g class="wlb-gem">${diamond}</g></g>
        <g class="wlb-dash">${pixels(-19, 25, 'ffffff\n......\nu.ttttt')}
        ${pixels(-14, 32, '...tt\n.....\nfff')}</g>`;
    }
    return output;
  }

  const css = `
    .wlb { --stride:1.04s; --lift:-1px; --swing:-56deg; --back:52deg; --wave:12deg }
    .wlb.wlb-run { --stride:.64s; --lift:-1.25px; --swing:-84deg; --back:90deg; --wave:17deg }
    .wlb .wlb-frame { opacity:0; animation:wlb-cell var(--stride) steps(1,end) infinite;
        animation-delay:calc(var(--stride) * var(--offset)) }
    .wlb .wlb-frame:first-child { opacity:1 }
    .wlb .wlb-body { animation:wlb-hop calc(var(--stride) / 2) steps(3,end) infinite }
    .wlb .wlb-near, .wlb .wlb-far, .wlb .wlb-scarf, .wlb .wlb-sprout, .wlb .wlb-blink {
        transform-box:fill-box }
    .wlb .wlb-near { transform-origin:85% 15%; animation:wlb-near var(--stride) steps(7,end) infinite }
    .wlb .wlb-far { transform-origin:15% 35%; animation:wlb-far var(--stride) steps(7,end) infinite }
    .wlb .wlb-scarf { transform-origin:90% 20%; animation:wlb-fly calc(var(--stride) / 2) steps(4,end) infinite }
    .wlb .wlb-sprout { transform-origin:50% 100%; animation:wlb-leaf var(--stride) steps(5,end) infinite }
    .wlb .wlb-blink { transform-origin:50% 65%; animation:wlb-blink 4.7s steps(2,end) infinite }
    .wlb.wlb-stand { --stride:3.4s; --swing:-8deg; --back:7deg; --wave:6deg }
    .wlb.wlb-stand .wlb-body { animation:wlb-idle var(--stride) steps(4,end) infinite }
    .wlb.wlb-stand .wlb-sprout { transform-origin:100% 100% }
    .wlb .wlb-star, .wlb .wlb-ring, .wlb .wlb-gem { transform-box:fill-box; transform-origin:center;
        animation:wlb-twinkle 2.8s steps(5,end) infinite }
    .wlb .wlb-ring { animation-delay:-1.5s }
    .wlb .wlb-gem { animation-delay:-.8s }
    .wlb .wlb-dash { animation:wlb-trail calc(var(--stride) / 2) steps(4,end) infinite }
    @keyframes wlb-cell { 0%{opacity:1} 12.5%,100%{opacity:0} }
    @keyframes wlb-hop { 0%,100%{transform:translateY(var(--lift))} 45%{transform:translateY(0)} }
    @keyframes wlb-idle { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-.8px)} }
    @keyframes wlb-near { 0%,100%{transform:rotate(0deg)} 50%{transform:rotate(var(--swing))} }
    @keyframes wlb-far { 0%,100%{transform:rotate(0deg)} 50%{transform:rotate(var(--back))} }
    @keyframes wlb-fly { 0%,100%{transform:rotate(-5deg)} 45%{transform:rotate(var(--wave))} }
    @keyframes wlb-leaf { 0%,100%{transform:rotate(-6deg)} 50%{transform:rotate(5deg)} }
    @keyframes wlb-blink { 0%,91%,96%,100%{transform:scaleY(1)} 93%,94%{transform:scaleY(.16)} }
    @keyframes wlb-twinkle { 0%,100%{transform:scale(1);opacity:1}
        55%{transform:translateY(-1px) scale(.62);opacity:.48} }
    @keyframes wlb-trail { 0%{transform:translateX(3px);opacity:0}
        40%{opacity:.9} 100%{transform:translateX(-3px);opacity:0} }
    @media (prefers-reduced-motion:reduce) { .wlb g { animation:none !important } }
  `;

  window.renderRobot = function renderRobot(phase = 'stand') {
    const pace = phase === 'run' ? 2 : phase === 'walk' ? 1 : 0;
    return `<g class="wlb wlb-${['stand', 'walk', 'run'][pace]}" transform="translate(0 -36)"
      shape-rendering="crispEdges" aria-hidden="true">
      <style>${css}</style>
      <path fill="#192b3a" d="M-13 35h26v1h-26z"/>
      <path fill="#233c4d" d="M-10 34h20v1h-20z"/>
      ${charms(pace)}<g>${legs(pace)}</g>${torso(pace)}
    </g>`;
  };
})();

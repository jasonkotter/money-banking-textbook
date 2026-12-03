```{=html}
<div class="dg"><svg viewBox="0 0 740 408" role="img" aria-label="A Norwegian company pays a Utah manufacturer 100,000 dollars. 1: the Oslo bank debits the company. 2: it sends a SWIFT message, which is the only thing that crosses the border. 3: the New York correspondent debits the Oslo bank's dollar account, which sits on the New York bank's own ledger. 4: the New York bank pays the manufacturer's bank over Fedwire or CHIPS, moving reserves at the Federal Reserve.">
<defs>
<marker id="ah-ch04-c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="ah" d="M0,0 L10,5 L0,10 z"/></marker>
<marker id="ah-ch04-cb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="ah blue" d="M0,0 L10,5 L0,10 z"/></marker>
</defs>
<text class="panel-title" x="20" y="24">Norway</text>
<text class="panel-title end" x="725" y="24">United States</text>
<line class="edge gray dash" x1="262" y1="10" x2="262" y2="356" style="stroke-width:2"/>
<text class="ctr xs" x="262" y="372">border</text>
<!-- Norway -->
<rect class="node" x="20" y="132" width="200" height="56" rx="8"/>
<text class="ctr b" x="120" y="156">Oslo bank</text><text class="ctr xs" x="120" y="174">no account at the Fed</text>
<rect class="node" x="20" y="280" width="200" height="56" rx="8"/>
<text class="ctr b" x="120" y="304">Norwegian company</text><text class="ctr xs" x="120" y="322">buys &#36;100,000 of equipment</text>
<path class="edge" d="M120,278 L120,192" marker-end="url(#ah-ch04-c)"/>
<circle class="fill-blue" cx="120" cy="235" r="10"/><text class="ctr b" x="120" y="240" style="fill:#fff;font-size:12px">1</text>
<text class="xs" x="136" y="232">debited the krone</text><text class="xs" x="136" y="246">value of &#36;100,000</text>
<!-- 2: SWIFT message -->
<path class="edge blue dash" d="M222,150 L300,150" marker-end="url(#ah-ch04-cb)"/>
<circle class="fill-blue" cx="242" cy="132" r="10"/><text class="ctr b" x="242" y="137" style="fill:#fff;font-size:12px">2</text>
<text class="ctr xs t-blue" x="262" y="112">SWIFT: a message only</text>
<!-- United States -->
<rect class="node blue" x="420" y="40" width="300" height="50" rx="8"/>
<text class="ctr b" x="570" y="62">Federal Reserve</text><text class="ctr xs" x="570" y="80">reserve accounts of both U.S. banks</text>
<rect class="node" x="302" y="120" width="220" height="140" rx="8"/>
<text class="ctr b" x="412" y="142">New York correspondent</text><text class="ctr xs" x="412" y="158">its ledger includes:</text>
<rect x="318" y="170" width="188" height="72" rx="6" style="fill:#F3E3D5;stroke:#C07849;stroke-dasharray:4 3"/>
<text class="ctr b t-orange" x="412" y="190" style="font-size:13px">Oslo bank's dollar account</text>
<text class="ctr xs" x="412" y="206">nostro to Oslo, vostro to New York</text>
<text class="ctr b t-red" x="412" y="230" style="font-size:15px">&minus;&#36;100,000</text>
<circle class="fill-blue" cx="318" cy="170" r="10"/><text class="ctr b" x="318" y="175" style="fill:#fff;font-size:12px">3</text>
<rect class="node" x="560" y="170" width="160" height="56" rx="8"/>
<text class="ctr b" x="640" y="194" style="font-size:14px">Manufacturer's bank</text><text class="ctr xs" x="640" y="212">credits its customer</text>
<rect class="node" x="560" y="290" width="160" height="56" rx="8"/>
<text class="ctr b" x="640" y="314" style="font-size:14px">Utah manufacturer</text><text class="ctr xs" x="640" y="332">is paid &#36;100,000</text>
<!-- 4: Fedwire or CHIPS through reserves -->
<path class="edge blue" d="M470,118 L470,94" marker-end="url(#ah-ch04-cb)"/>
<path class="edge blue" d="M640,94 L640,166" marker-end="url(#ah-ch04-cb)"/>
<text class="end xs t-blue" x="462" y="110">debit reserves</text>
<text class="xs t-blue" x="648" y="130">credit reserves</text>
<circle class="fill-blue" cx="555" cy="108" r="10"/><text class="ctr b" x="555" y="113" style="fill:#fff;font-size:12px">4</text>
<text class="xs" x="530" y="136">Fedwire or CHIPS</text>
<path class="edge" d="M640,228 L640,286" marker-end="url(#ah-ch04-c)"/>
<text class="xs" x="20" y="400">No dollars cross the border: every change is a ledger entry, and the border is crossed only by a message.</text>
</svg></div>
<p class="fig-caption"><b>Figure @@N@@. A cross-border payment is a message and two sets of ledger entries.</b> A cross-border payment is a message and two sets of ledger entries: the correspondent debits the foreign bank's dollar account, then pays the supplier's bank over Fedwire or CHIPS. Illustrative; adapted in structure from Steinsson, <i>Money and Banking</i>, Figure 2.</p>
```

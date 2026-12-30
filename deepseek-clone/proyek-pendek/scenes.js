cast("nadia","girl",{hair:"pony",hairCol:"#3a2418",top:"hoodie",topCol:"#c8452e",pants:"#2c3f6b"});
cast("galih","boy",{hair:"messy",hairCol:"#2f1b10",top:"varsity",topCol:"#3f7f78",pants:"#2c3f6b",backpack:"#d9a441"});
cast("mas_andi","man",{hair:"short",top:"plain",topCol:"#3f7f78",pants:"#2c3f6b"});
cast("pak_budi","man",{hair:"short",top:"robe",topCol:"#3f7f78",pants:"#2c3f6b",mustache:1});
make("sarong",(b,o)=>{b.box("#f0e6d2",0,0,0,0.65,0.08,0.65,{r:0.05});});
shot(1,{place:"park",time:"morning",people:[p("nadia",-0.6,0.2,["point","bertambah","shock"],["wonder","bertambah","happy"],{to:"cam"}),p("galih",0.6,0.2,["stand","bertambah","point"],["calm","bertambah","wonder"],{to:"cam"})],things:[["shelf",0,-0.8],["book",-0.4,-0.5,{pop:"bertambah"}],["book",0.4,-0.5,{pop:"bertambah"}]],cam:look(["nadia","galih"],"full")});
shot(2,{place:"park",time:"morning",people:[p("nadia",-0.6,0.2,["stand","curiga","cross"],["suspect","curiga","worried"],{to:"cam"}),p("galih",0.6,0.2,["stand","tuyul","shiver"],["calm","tuyul","scared"],{to:"cam"})],cam:look(["nadia","galih"],"full")});
shot(3,{place:"park",time:"morning",people:[p("galih",0.6,0.2,["think","mengambil","shrug"],["wonder","mengambil","silly"],{to:"nadia"}),p("nadia",-0.6,0.2,["listen","mengambil","cross"],["suspect","mengambil","smug"],{to:"galih"})],cam:look(["galih","nadia"],"full")});

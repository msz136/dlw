# 从有限格点方程到半离散 Maccari 系统

本文只整理 Yu–Xu [式 (32)](https://doi.org/10.1103/PhysRevE.91.062902) 的构造。正文以两条有限双线性方程为起点：引用第一条，短证第二条，随后展示两次 Miwa 极限及物理归一化。标量 Hirota–Miwa 的成对移位和 B 型约化是这两条关系的上游，可参见[共同母式的详细推导](maccari_common_parent_options_20261203.html#b-reduction)，不必在本节重做。

## 中文正文初稿

### 1. 有限格点方程

我们从同一组 BKP 型格点场 $F,G,H$ 的两条有限双线性关系出发。第一条控制波函数在两个格点方向上的相容关系；第二条描述源方向的移位如何与同一空间格边两端的短波相耦合。令 $T_a,T_b$ 为普通格点移位，下标表示施加相应移位；固定 $T_1:n\mapsto n+1$，另记 $S_c$ 为源步。两条关系为

$
F G_{ab}-G F_{ab}=\frac{a+b}{a-b}(F_bG_a-F_aG_b),\tag{L1}
$

$
(S_cF_{n+1})F_n-F_{n+1}(S_cF_n)
=2c\bigl(G_{n+1}^{[c]}H_n^{[c]}-G_n^{[c]}H_{n+1}^{[c]}\bigr).\tag{L2}
$

(L1) 是 [Fu–Nijhoff 式 (4.10)](https://arxiv.org/pdf/1612.04711#page=16) 的双线性写法：将波函数写为 $G/F$，取其移位参数 $p=1/a,\ q=1/b$。在如下 Pfaffian 实现中，$F=(M)$、$G=(d,\beta,M)$、$H=(d,\gamma,M)$，括号表示取 Pfaffian；$G^{[c]},H^{[c]}$ 只在各自边框中将源振幅 $\Psi_j$ 换成 $\Psi_j/(1-cP_j)$，核心不随这个上标移位。

**(L2) 的短证。** 空间步与源步在同一反对称核心 $M$ 上的增量分别为 $d_1\wedge d$ 和 $-2c\,\beta_c\wedge\gamma_c$，其中 $u\wedge v=uv^{\mathsf T}-vu^{\mathsf T}$。两步分别改变空间块和源块，因此组合步的增量是二者相加。设边框之间的配对 $(d,d_1)=1,\ (\beta_c,\gamma_c)=(2c)^{-1}$，其余边框之间的配对为零。将四边框 Plücker 恒等式中的角点和交叉配对识别为

$
\begin{array}{c|c}
\text{加边的 Pfaffian}&\text{对应的格点量}\\ \hline
(d,d_1,M)& F_{n+1}\\
(\beta_c,\gamma_c,M)& (S_cF_n)/(2c)\\
(d,d_1,\beta_c,\gamma_c,M)&(S_cF_{n+1})/(2c)\\
(d,\beta_c,M),\ (d_1,\beta_c,M)&G_n^{[c]},\ G_{n+1}^{[c]}\\
(d,\gamma_c,M),\ (d_1,\gamma_c,M)&H_n^{[c]},\ H_{n+1}^{[c]}
\end{array}
$

前三行由秩二 Pfaffian 加边公式得到，后两行是固定源边框、把空间振幅从 $d$ 换成 $d_1$ 的波函数。用 $[XY]=(X,Y,M)$、$[XYZW]=(X,Y,Z,W,M)$ 简写，恒等式为

$
[XYZW]F=[XY][ZW]-[XZ][YW]+[XW][YZ].
$

取 $X=d,\ Y=d_1,\ Z=\beta_c,\ W=\gamma_c$，则双步与零步的乘积减去两个单步的乘积，恰等于两个带相反符号的短波交叉乘积。乘回 $2c$，即得 (L2)。例如，源更新的秩二系数直接来自
$
\frac{1+cP_i}{1-cP_i}\frac{1+cP_j}{1-cP_j}-1
=\frac{2c(P_i+P_j)}{(1-cP_i)(1-cP_j)}:
$
乘到源块的 Cauchy 核 $-\Psi_i\Psi_j/(P_i+P_j)$ 上，分子 $P_i+P_j$ 与分母相消。

这里有三个层次：(L1)–(L2) 是约束格点场的**方程**，并非任意 $F,G,H$ 都满足；Plücker 关系是证明这组 Pfaffian 满足构造所用关系的**代数恒等式**；下面连续化的是方程中的**移位**。这里不把两条关系声称为对任意初值均闭合且适定的更新算法。

### 2. 两个 Miwa 极限

保留 $T_1$，空间格距 $h$ 不取零。第一条取 $a=1,\ b=(1-\eta)/(1+\eta)$。在空间谱因子 $R_a(z)=(1+az)/(1-az)$ 上，

$
\frac{R_b(z)}{R_1(z)}=1-\eta\bigl(R_1(z)-R_1(z)^{-1}\bigr)+O(\eta^2).
$

因此用 $T_bT_1^{-1}=1-\eta\partial_\sigma+O(\eta^2)$ 定义相对步的连续流。此时 $(1+b)/(1-b)=1/\eta$；(L1) 右侧的括号零阶项相消，一阶项为 $\eta D_\sigma G_{n+1}\cdot F_{n+1}$。令 $\eta\to0$ 并把格点往回移一步，得到

$
D_\sigma G_n\cdot F_n=G_{n+1}F_{n-1}-G_{n-1}F_{n+1}.\tag{M1}
$

源谱因子为 $R_c(P)=1+2cP+O(c^2)$，即 $S_c=1+2c\partial_\zeta+O(c^2)$。将 (L2) 除以 $2c$，并用 $G^{[c]}\to G,\ H^{[c]}\to H$，得到

$
D_\zeta F_{n+1}\cdot F_n=G_{n+1}H_n-G_nH_{n+1}.\tag{M2}
$

(M1) 和 (M2) 也是 [Chen 等，引理 3.1 的式 (25)、(27)](https://arxiv.org/pdf/1509.06996#page=6) 在单短波分量下的形式。这里给出了它们如何从所选有限关系产生。

### 3. 为什么要换坐标和相位

目标长波方程用到 $\partial_t+\partial_y$，它恰好保持 $t-y$ 不变，因此取

$
\sigma=-(t-y)/h^2,\qquad
\zeta=-ihy/4,\qquad
\partial_t=-h^{-2}\partial_\sigma,\qquad
(4/h)(\partial_t+\partial_y)=-i\partial_\zeta.
$

在 (M1) 中，前后格点是相减的。取 $\alpha_n=i^n e^{2i\sigma}$ 并设
$f_n=F_n,\ g_n=\alpha_nG_n,\ \widetilde g_n=\alpha_n^{-1}H_n$。
由于 $\alpha_{n\pm1}=\pm i\alpha_n$，空间相位把差变成和；时间相位补出中心项 $-2g_nf_n/h^2$，使所得空间算子在零波数上消失。具体地，

$
iD_tg_n\cdot f_n+
\frac{g_{n+1}f_{n-1}+g_{n-1}f_{n+1}-2g_nf_n}{h^2}
=\frac{i\alpha_n}{h^2}\bigl[-D_\sigma G_n\cdot F_n+
G_{n+1}F_{n-1}-G_{n-1}F_{n+1}\bigr]=0.
$

同时，$g_{n+1}\widetilde g_n+g_n\widetilde g_{n+1}
=i(G_{n+1}H_n-G_nH_{n+1})$。用 (M2) 并施加局部共轭 $\widetilde g_n=\overline{g_n}$，即得

$
\frac4h(D_t+D_y)f_{n+1}\cdot f_n
+g_{n+1}\overline{g_n}+g_n\overline{g_{n+1}}=0.
$

这两条就是 Yu–Xu 的半离散双线性系统 (32)。Miwa 极限负责把两条离散方向变成连续流，后续坐标与相位变换负责将这些流写成物理变量下的形式。这里推导的是方程层面的极限，并不主张任意离散初值的解都收敛。

### 4. 一句话接回 τ 函数

同样的极限作用在上述格点系统的 Pfaffian 解族上：空间因子保留为格点幂，另外两个因子变成连续指数。做同一归一化，在 $h=1$ 时得到 Yu–Xu 附录 (A4)–(A6) 的 $N$ 孤子 τ 函数。具体谱核的对应可另见 [BKP 草稿 §3](maccari_paper_draft_bkp_20261203.html)，不用在正文重做任意 $N$ 的验证。

## English draft

### From finite lattice equations to the semi-discrete Maccari system

We start from the two finite bilinear equations (L1) and (L2) in the B-type reduction of the Hirota–Miwa framework. Equation (L1) is the bilinear form of the BKP wave-function relation in Fu and Nijhoff, Eq. (4.10), with wave function $G/F$ and reciprocal step parameters. Equation (L2) couples the source shift to the short-wave components at neighboring spatial sites. These are equations for the lattice fields; the Pfaffian Plücker identity is the algebraic tool used to establish that the bordered Pfaffian family satisfies them.

To obtain (L2), represent the spatial and source shifts as the rank-two updates $d_1\wedge d$ and $-2c\,\beta_c\wedge\gamma_c$, respectively, of the same skew core. In the four-border Plücker relation, pairing the spatial borders together and the source borders together gives the product of the two singly shifted tau functions. The full four-border Pfaffian gives the doubly shifted tau function, while the core gives the unshifted one. With the normalization shown in the table, the difference of these two products is the left-hand side of (L2) divided by $2c$. The remaining pairings attach the source borders to opposite ends of the spatial edge, giving $G_{n+1}^{[c]}H_n^{[c]}$ and $G_n^{[c]}H_{n+1}^{[c]}$ with opposite signs.

We retain $T_1$ as the spatial lattice step. For (L1), the choice $b=(1-\eta)/(1+\eta)$ gives a small relative shift $T_bT_1^{-1}=1-\eta\partial_\sigma+O(\eta^2)$. The zeroth-order term in $F_bG_a-F_aG_b$ vanishes, and the prefactor $1/\eta$ selects the first-order term. Shifting the resulting equation back by one site gives (M1). For (L2), $S_c=1+2c\partial_\zeta+O(c^2)$; dividing by $2c$ and passing to the limit gives (M2). The two limiting relations agree with Chen et al., Eqs. (25) and (27), for one short-wave component.

The long-wave derivative in (32) is $\partial_t+\partial_y$, which leaves $t-y$ invariant. We therefore take $\sigma=-(t-y)/h^2$ and scale the source coordinate as $\zeta=-ihy/4$. The spatial factor $i^n$ converts the difference of neighboring terms in (M1) to a sum, and the temporal phase $e^{2i\sigma}$ supplies the central term so that the resulting spatial operator vanishes at zero wavenumber. Applying the inverse phase to $H_n$ and imposing local conjugation converts the right-hand side of (M2) into the symmetric short-wave product in (32b). These limits and normalizations yield (32), with the spatial lattice unchanged. Applied to the Pfaffian family, the same procedure recovers the Yu–Xu $N$-soliton tau functions in their $h=1$ normalization.

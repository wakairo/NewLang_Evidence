	.file	"plain.c"
	.text
	.type	nl_fn_11, @function
nl_fn_11:
.LFB0:
	.cfi_startproc
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register 6
	movl	%edi, %eax
	movb	%al, -52(%rbp)
	movb	$91, -2(%rbp)
	movb	$16, -3(%rbp)
	movzbl	-3(%rbp), %eax
	movb	%al, -29(%rbp)
	movzbl	-2(%rbp), %eax
	movb	%al, -28(%rbp)
	movzwl	-29(%rbp), %eax
	movw	%ax, -31(%rbp)
	cmpb	$0, -52(%rbp)
	je	.L2
	leaq	-31(%rbp), %rax
	movq	%rax, -16(%rbp)
	movb	$67, -17(%rbp)
	movq	-16(%rbp), %rax
	movzbl	(%rax), %eax
	movb	%al, -18(%rbp)
	movq	-16(%rbp), %rax
	movzbl	-17(%rbp), %edx
	movb	%dl, (%rax)
	movzbl	-18(%rbp), %eax
	movb	%al, -19(%rbp)
	movzbl	-19(%rbp), %eax
	movb	%al, -1(%rbp)
	jmp	.L3
.L2:
	movzbl	-31(%rbp), %eax
	movb	%al, -1(%rbp)
.L3:
	movzbl	-1(%rbp), %eax
	movb	%al, -20(%rbp)
	movzbl	-31(%rbp), %eax
	movb	%al, -21(%rbp)
	movzbl	-30(%rbp), %eax
	movb	%al, -22(%rbp)
	movzbl	-21(%rbp), %eax
	movb	%al, -23(%rbp)
	movzbl	-20(%rbp), %eax
	movb	%al, -24(%rbp)
	movzbl	-24(%rbp), %eax
	movb	%al, -34(%rbp)
	movzbl	-23(%rbp), %eax
	movb	%al, -33(%rbp)
	movzbl	-22(%rbp), %eax
	movb	%al, -32(%rbp)
	movzwl	-34(%rbp), %eax
	movw	%ax, -27(%rbp)
	movzbl	-32(%rbp), %eax
	movb	%al, -25(%rbp)
	movl	$0, %eax
	movzwl	-27(%rbp), %edx
	movzwl	%dx, %edx
	movw	$0, %ax
	orq	%rdx, %rax
	movzbl	-25(%rbp), %edx
	movzbl	%dl, %edx
	salq	$16, %rdx
	andq	$-16711681, %rax
	orq	%rdx, %rax
	popq	%rbp
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE0:
	.size	nl_fn_11, .-nl_fn_11
	.type	nl_fn_10, @function
nl_fn_10:
.LFB1:
	.cfi_startproc
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register 6
	subq	$32, %rsp
	movq	$2, -8(%rbp)
	movq	$9, -16(%rbp)
	movq	-8(%rbp), %rax
	cmpq	-16(%rbp), %rax
	setb	%al
	movb	%al, -17(%rbp)
	movzbl	-17(%rbp), %eax
	movb	%al, -18(%rbp)
	movq	-16(%rbp), %rax
	cmpq	-8(%rbp), %rax
	setb	%al
	movb	%al, -19(%rbp)
	movzbl	-19(%rbp), %eax
	movb	%al, -20(%rbp)
	movzbl	-18(%rbp), %eax
	movb	%al, -21(%rbp)
	movzbl	-21(%rbp), %eax
	movl	%eax, %edi
	call	nl_fn_11
	cltq
	movb	%al, -25(%rbp)
	movzbl	%ah, %edx
	movb	%dl, -24(%rbp)
	shrq	$16, %rax
	andb	$-1, %ah
	movb	%al, -23(%rbp)
	movzbl	-20(%rbp), %eax
	movb	%al, -22(%rbp)
	movzbl	-22(%rbp), %eax
	movl	%eax, %edi
	call	nl_fn_11
	cltq
	movb	%al, -28(%rbp)
	movzbl	%ah, %edx
	movb	%dl, -27(%rbp)
	shrq	$16, %rax
	andb	$-1, %ah
	movb	%al, -26(%rbp)
	nop
	leave
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE1:
	.size	nl_fn_10, .-nl_fn_10
	.globl	main
	.type	main, @function
main:
.LFB2:
	.cfi_startproc
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register 6
	call	nl_fn_10
	movl	$0, %eax
	popq	%rbp
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE2:
	.size	main, .-main
	.ident	"GCC: (Debian 14.2.0-19) 14.2.0"
	.section	.note.GNU-stack,"",@progbits

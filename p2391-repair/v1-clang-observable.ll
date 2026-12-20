; ModuleID = 'first-v1/v-before/emit.c'
source_filename = "first-v1/v-before/emit.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-unknown-linux-gnu"

@.str = private unnamed_addr constant [27 x i8] c"NewLang: assertion failed\0A\00", align 1
@stderr = external local_unnamed_addr global ptr, align 8

; Function Attrs: nounwind uwtable
define dso_local noundef i32 @main() local_unnamed_addr #0 {
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 1, i24 67587) #4
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 2, i24 67587) #4
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 0, i24 139054) #4
  ret i32 0
}

; Function Attrs: nounwind uwtable
define internal fastcc void @nl_fn_14(i8 noundef zeroext range(i8 0, 3) %0, i24 range(i24 67587, 139055) %1) unnamed_addr #0 {
  %3 = lshr i24 %1, 8
  %4 = lshr i24 %1, 16
  %5 = tail call noalias ptr @malloc(i64 noundef 1) #5
  %6 = icmp eq ptr %5, null
  br i1 %6, label %17, label %7

7:                                                ; preds = %2
  store i8 46, ptr %5, align 1, !tbaa !9
  %8 = tail call noalias ptr @malloc(i64 noundef 2) #5
  %9 = icmp eq ptr %8, null
  br i1 %9, label %10, label %11

10:                                               ; preds = %7
  tail call void @free(ptr noundef nonnull %5) #5
  br label %17

11:                                               ; preds = %7
  store i8 31, ptr %8, align 1, !tbaa !9
  %12 = getelementptr inbounds nuw i8, ptr %8, i64 1
  store i8 2, ptr %12, align 1, !tbaa !9
  %13 = load i16, ptr %8, align 1
  tail call void @free(ptr noundef nonnull %8) #5
  tail call void @free(ptr noundef nonnull %5) #5
  %14 = zext i16 %13 to i32
  %15 = shl nuw i32 %14, 16
  %16 = or disjoint i32 %15, 11776
  br label %17

17:                                               ; preds = %2, %10, %11
  %18 = phi i32 [ %16, %11 ], [ 17302273, %2 ], [ 17302274, %10 ]
  %19 = lshr i32 %18, 16
  %20 = lshr i32 %18, 24
  %21 = trunc i32 %18 to i8
  %22 = icmp eq i8 %0, %21
  br i1 %22, label %26, label %23

23:                                               ; preds = %17
  %24 = load ptr, ptr @stderr, align 8, !tbaa !10
  %25 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %24) #6
  tail call void @abort() #7
  unreachable

26:                                               ; preds = %17
  %27 = lshr i32 %18, 8
  %28 = and i32 %27, 255
  %29 = and i24 %1, 255
  %30 = zext nneg i24 %29 to i32
  %31 = icmp eq i32 %28, %30
  br i1 %31, label %35, label %32

32:                                               ; preds = %26
  %33 = load ptr, ptr @stderr, align 8, !tbaa !10
  %34 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %33) #6
  tail call void @abort() #7
  unreachable

35:                                               ; preds = %26
  %36 = and i32 %19, 255
  %37 = and i24 %3, 255
  %38 = zext nneg i24 %37 to i32
  %39 = icmp eq i32 %36, %38
  br i1 %39, label %43, label %40

40:                                               ; preds = %35
  %41 = load ptr, ptr @stderr, align 8, !tbaa !10
  %42 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %41) #6
  tail call void @abort() #7
  unreachable

43:                                               ; preds = %35
  %44 = zext nneg i24 %4 to i32
  %45 = icmp eq i32 %20, %44
  br i1 %45, label %49, label %46

46:                                               ; preds = %43
  %47 = load ptr, ptr @stderr, align 8, !tbaa !10
  %48 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %47) #6
  tail call void @abort() #7
  unreachable

49:                                               ; preds = %43
  ret void
}

; Function Attrs: cold nofree noreturn nounwind
declare void @abort() local_unnamed_addr #1

; Function Attrs: nounwind
declare noalias ptr @malloc(i64 noundef) local_unnamed_addr #2

; Function Attrs: nounwind
declare void @free(ptr noundef) local_unnamed_addr #2

; Function Attrs: nofree nounwind
declare noundef i64 @fwrite(ptr noundef readonly captures(none), i64 noundef, i64 noundef, ptr noundef captures(none)) local_unnamed_addr #3

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-builtin-free" "no-builtin-malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { cold nofree noreturn nounwind "no-builtin-free" "no-builtin-malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { nounwind "no-builtin-free" "no-builtin-malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { nofree nounwind }
attributes #4 = { "no-builtin-free" "no-builtin-malloc" }
attributes #5 = { nobuiltin nounwind "no-builtin-free" "no-builtin-malloc" }
attributes #6 = { cold }
attributes #7 = { cold noreturn nounwind "no-builtin-free" "no-builtin-malloc" }

!llvm.module.flags = !{!0, !1, !2}
!llvm.ident = !{!3}
!llvm.errno.tbaa = !{!4}

!0 = !{i32 8, !"PIC Level", i32 2}
!1 = !{i32 7, !"PIE Level", i32 2}
!2 = !{i32 7, !"uwtable", i32 2}
!3 = !{!"clang version 23.1.3 (https://github.com/llvm/llvm-project 0d261d1ca552c95a8f007e061c787ac7132fbcbc)"}
!4 = !{!5, !6, i64 0}
!5 = !{!"__libc_errno", !6, i64 0}
!6 = !{!"int", !7, i64 0}
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = !{!7, !7, i64 0}
!10 = !{!11, !11, i64 0}
!11 = !{!"p1 _ZTS8_IO_FILE", !12, i64 0}
!12 = !{!"any pointer", !7, i64 0}
